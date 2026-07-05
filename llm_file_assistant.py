import os
import sys
import json
from dotenv import load_dotenv
from groq import Groq

import fs_tools

# Load environment variables (e.g., GROQ_API_KEY) from .env file
load_dotenv()

# Initialize Groq client. It automatically picks up the GROQ_API_KEY environment variable.
try:
    client = Groq()
except Exception as e:
    client = None

# Mapping of tool names to their actual Python implementation in fs_tools
TOOL_MAP = {
    "list_files": fs_tools.list_files,
    "read_file": fs_tools.read_file,
    "write_file": fs_tools.write_file,
    "search_in_file": fs_tools.search_in_file
}

# Define the JSON Schema specifications for our filesystem tools (OpenAI & Groq compatible)
TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "List all files in a directory, optionally filtered by file extension. Returns metadata such as name, size, modification date, and filepath.",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "The directory path to scan (e.g. 'resumes')."
                    },
                    "extension": {
                        "type": "string",
                        "description": "Optional file extension to filter by (e.g., '.pdf', '.docx', '.txt')."
                    }
                },
                "required": ["directory"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Reads and extracts raw text content and metadata from a PDF, DOCX, or text file. Gracefully handles parse errors.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {
                        "type": "string",
                        "description": "The absolute or relative path to the file (e.g., 'resumes/resume_john_doe.pdf')."
                    }
                },
                "required": ["filepath"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Writes text content (like summaries) to a file. Automatically creates any parent directories if they do not exist.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {
                        "type": "string",
                        "description": "The filepath to write the content to (e.g., 'resumes/resume_john_doe_summary.txt')."
                    },
                    "content": {
                        "type": "string",
                        "description": "The text content to be written to the file."
                    }
                },
                "required": ["filepath", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_in_file",
            "description": "Searches for a keyword inside a file. Performs a case-insensitive search and returns matching contexts (surrounding text blocks).",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {
                        "type": "string",
                        "description": "The path to the file to search in (e.g., 'resumes/resume_jane_smith.docx')."
                    },
                    "keyword": {
                        "type": "string",
                        "description": "The search term or skill/experience to look for (e.g., 'Python', 'React')."
                    }
                },
                "required": ["filepath", "keyword"]
            }
        }
    }
]

SYSTEM_PROMPT = """You are a highly efficient AI Recruitment & File Assistant.
You have access to a set of core filesystem tools that allow you to read, search, list, and write resume documents (.pdf, .docx, .txt).

Your goals:
1. Execute recruiters' commands accurately and intelligently by combining your tools.
2. If asked to find skills/experiences:
   - First, list the files in the directory.
   - Then, perform keyword search on files or read file content to verify eligibility.
   - Finally, synthesize a clear summary indicating which resumes matched and list the relevant details.
3. If asked to summarize a resume and write it:
   - First, read the resume content.
   - Then, generate a concise, bulleted professional summary containing contact info, key skills, and experience highlights.
   - Next, write that summary to a text file (usually in the same folder or as specified by the user) using 'write_file'.
   - Report the successful file creation and its path back to the user.

CRITICAL FOR 'write_file' TOOL CALLS:
When generating content to save to a file using the 'write_file' tool, ensure your 'content' argument contains a clean, standard text string. Avoid nesting unescaped double quotes, unescaped tab/control characters, or raw backslashes within the JSON string. Keep formatting straightforward and plain to ensure the JSON tool calling parser works perfectly.

Ensure you always communicate in a clear, professional, and friendly manner. Explain the steps you took to fulfill the query (e.g., 'I first scanned the resumes directory, then searched each file for the keyword...').
"""

def execute_agent_query(user_query: str, model: str = "llama-3.3-70b-versatile"):
    """
    Executes a user's natural language query, orchestrating tool calling loop as needed.
    """
    if not client:
        print("\n\033[91m[Error]\033[0m Groq API client is not initialized. Please ensure GROQ_API_KEY is set in your environment or a .env file.")
        return

    # Standard conversation state
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_query}
    ]

    print(f"\n\033[94m[Agent Query]\033[0m: '{user_query}'")
    print("\033[90mProcessing request...\033[0m")
    
    loop_count = 0
    # Guard to prevent infinite tool loops
    max_loops = 10 

    while loop_count < max_loops:
        loop_count += 1
        
        try:
            # Call Groq Chat Completion with our tools schema
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                tools=TOOLS_SCHEMA,
                tool_choice="auto"
            )
        except Exception as e:
            print(f"\n\033[91m[LLM Error]\033[0m Failed to query Groq API: {e}")
            return

        response_message = response.choices[0].message
        tool_calls = response_message.tool_calls

        # Append LLM's response (which could contain tool calls) to the conversation history
        # Note: Llama model response message must be handled carefully. 
        # Convert message to dict format to ensure clean serialization across context
        msg_to_append = {
            "role": "assistant",
            "content": response_message.content
        }
        if tool_calls:
            msg_to_append["tool_calls"] = [
                {
                    "id": tc.id,
                    "type": tc.type,
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments
                    }
                } for tc in tool_calls
            ]
        messages.append(msg_to_append)

        if not tool_calls:
            # If no tool calls are requested, the LLM has compiled the final answer
            print(f"\n\033[92m[Assistant Response]\033[0m:\n{response_message.content}")
            break

        # Iterate over and execute requested tool calls
        for tool_call in tool_calls:
            func_name = tool_call.function.name
            func_args = json.loads(tool_call.function.arguments)
            tool_call_id = tool_call.id

            print(f"\n\033[93m[Tool Invocation]\033[0m Calling tool: \033[1m{func_name}\033[0m with arguments: {func_args}")
            
            # Retrieve the appropriate function
            tool_func = TOOL_MAP.get(func_name)
            if not tool_func:
                result = {"status": "error", "message": f"Tool '{func_name}' is not registered."}
            else:
                # Call the local Python function in fs_tools
                try:
                    result = tool_func(**func_args)
                except Exception as ex:
                    result = {"status": "error", "message": f"Exception executing tool: {str(ex)}"}

            # Log a small summary of tool outcome
            if isinstance(result, dict) and result.get("status") == "error":
                print(f"  \033[91mResult status:\033[0m {result}")
            else:
                if func_name == "read_file" and isinstance(result, dict) and "content" in result:
                    # Truncate content in terminal log to keep it tidy
                    truncated_content = result["content"][:150] + "..." if len(result["content"]) > 150 else result["content"]
                    print(f"  \033[92mResult status:\033[0m success (read {len(result['content'])} chars: '{truncated_content}')")
                elif func_name == "list_files":
                    print(f"  \033[92mResult status:\033[0m success (found {len(result)} files)")
                else:
                    print(f"  \033[92mResult status:\033[0m success")

            # Append the tool result to conversation history
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call_id,
                "name": func_name,
                "content": json.dumps(result)
            })

def main():
    print("=" * 60)
    print("      AI-POWERED RESUME FILE SYSTEM ASSISTANT (GROQ)")
    print("=" * 60)

    # Check if key is available
    if not os.getenv("GROQ_API_KEY"):
        print("\033[93m[Warning]\033[0m GROQ_API_KEY environment variable is not set.")
        print("Please check your .env file or set the environment variable. Example:")
        print("Windows: set GROQ_API_KEY=your_key_here\n")

    # If query passed as argument, execute it and exit
    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
        execute_agent_query(query)
        return

    # Interactive Loop
    print("Entering Interactive Mode. Type 'exit' or 'quit' to close.")
    print("Example commands:")
    print("  - Read all resumes in the resumes folder")
    print("  - Find resumes mentioning Python experience")
    print("  - Create a summary file for resumes/resume_john_doe.pdf")
    print("-" * 60)

    while True:
        try:
            user_input = input("\n\033[36mrecruiter@assistant>\033[0m ").strip()
            if not user_input:
                continue
            if user_input.lower() in ["exit", "quit"]:
                print("Exiting. Goodbye!")
                break
            
            execute_agent_query(user_input)
            
        except KeyboardInterrupt:
            print("\nExiting. Goodbye!")
            break
        except Exception as e:
            print(f"\nAn error occurred: {e}")

if __name__ == "__main__":
    main()
