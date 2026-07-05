# Architecture Design: AI-Powered Resume File System Assistant

This document outlines the detailed system architecture, component breakdown, and data flow for the AI-Powered Resume File System Assistant.

---

## 1. System Overview

The system is designed as a modular, tool-augmented LLM agent. It decouples the core file system operations from the natural language reasoning layer. This ensures that the file system tools can be tested, maintained, and updated independently, while the LLM acts as the central controller ("brain") that reasons and dispatches calls to these tools.

### High-Level Architecture Diagram
```mermaid
graph TD
    User([User / Recruiter]) -->|Natural Language Query| Agent[LLM File Assistant <br/> llm_file_assistant.py]
    Agent -->|1. Parse & Reason| LLM_Model[LLM Provider <br/> OpenAI / Anthropic / Gemini]
    LLM_Model -->|2. Decide Tool & Arguments| Agent
    
    subgraph Core Tools [fs_tools.py]
        direction TB
        tool_list[list_files]
        tool_read[read_file]
        tool_write[write_file]
        tool_search[search_in_file]
    end

    Agent -->|3. Invoke Tool| CoreTools[fs_tools.py]
    
    subgraph Data Layer [Local Directory]
        direction LR
        pdf_resumes[PDF Resumes]
        docx_resumes[DOCX Resumes]
        txt_resumes[TXT Resumes]
        summaries[Generated Summaries]
    end

    tool_list -->|Read Metadata| DataLayer
    tool_read -->|Extract Text| DataLayer
    tool_search -->|Scan Text| DataLayer
    tool_write -->|Write File| DataLayer

    CoreTools -->|4. Return Structured Data| Agent
    Agent -->|5. Synthesize Final Answer| LLM_Model
    LLM_Model -->|6. User Response| Agent
    Agent -->|Response / Result| User
```

---

## 2. Component Architecture

### A. Core File System Tools (`fs_tools.py`)
This module contains standard Python utility functions that act as the interface between our application and the local storage.

```mermaid
classDiagram
    class fs_tools {
        +list_files(directory: str, extension: str) list
        +read_file(filepath: str) dict
        +write_file(filepath: str, content: str) dict
        +search_in_file(filepath: str, keyword: str) dict
    }
    
    class PDFParser {
        +extract_text(filepath: str) str
    }
    
    class DocxParser {
        +extract_text(filepath: str) str
    }
    
    class TxtParser {
        +extract_text(filepath: str) str
    }

    fs_tools ..> PDFParser : uses
    fs_tools ..> DocxParser : uses
    fs_tools ..> TxtParser : uses
```

#### Detailed Tool Responsibilities:
1. **`list_files`**:
   - Uses `pathlib` for modern, safe path manipulations.
   - Scans the target directory, filters by file extension if provided, and extracts file metadata (`name`, `size`, `modified_date`).
2. **`read_file`**:
   - Detects file extension (.txt, .pdf, .docx).
   - Routes to the appropriate parser:
     - **TXT Parser**: Standard Python `open()` with UTF-8 decoding and fallback mechanisms (e.g., handling `UnicodeDecodeError` by trying `latin1` or using `chardet`).
     - **PDF Parser**: Uses `pypdf` or `pdfplumber` to extract text page-by-page.
     - **DOCX Parser**: Uses `python-docx` to iterate through paragraphs and tables.
   - Returns a structured dictionary: `{"status": "success", "content": "extracted_text", "metadata": {...}}` or `{"status": "error", "message": "error_detail"}`.
3. **`write_file`**:
   - Ensures target parent directories exist using `os.makedirs(exist_ok=True)`.
   - Safely writes content to disk using context managers.
4. **`search_in_file`**:
   - Opens the file, extracts the text, and searches for the keyword using case-insensitive string matching or regular expressions.
   - Captures contextual snippets (e.g., 100 characters before and after the keyword) to provide relevant context back to the LLM.

---

### B. LLM Integration Layer (`llm_file_assistant.py`)
This component orchestrates the overall flow. It binds the tools, manages the conversation loop, and executes tool actions.

```mermaid
graph TD
    Start[User inputs Natural Language Prompt] --> Bind[1. Bind fs_tools to LLM Tool Specifications]
    Bind --> CallLLM[2. Call LLM with Prompt and Tool Schema]
    CallLLM --> CheckToolCall{3. Did LLM request Tool execution?}
    
    CheckToolCall -->|Yes| ExecTool[4. Parse Tool Name & Arguments]
    ExecTool --> Dispatch[5. Dispatch call to fs_tools.py]
    Dispatch --> ReturnResult[6. Receive structured dictionary back]
    ReturnResult --> SendResultToLLM[7. Send tool result back to LLM context]
    SendResultToLLM --> CallLLM
    
    CheckToolCall -->|No| Respond[8. Return final synthesized answer to user]
    Respond --> End[Done]
```

#### Detailed Layer Responsibilities:
- **Tool Mapping**: Standardizes the functions in `fs_tools.py` into JSON schemas readable by the LLM (e.g., OpenAI Tool Calling format).
- **Execution Loop**:
  - Receives a user's instruction (e.g., *"Find resumes with Python"*).
  - Supplies the instruction along with the schemas of `list_files`, `read_file`, `write_file`, and `search_in_file` to the LLM.
  - If the LLM requests a tool call (e.g., `list_files(directory="resumes")`), the assistant executes the designated python function, captures the return value, feeds it back to the LLM, and lets the LLM decide the next step.
  - This cycle continues until the LLM generates a final response (no more tool calls requested).

---

## 3. End-to-End Sequence Flows

### Scenario: "Create a summary file for resume_john_doe.pdf"
This demonstrates how the LLM seamlessly coordinates multiple tools to complete a multi-step user goal.

```mermaid
sequenceDiagram
    autonumber
    actor User as Recruiter
    participant A as LLM File Assistant
    participant LLM as LLM Provider
    participant FS as fs_tools.py
    participant Disk as Local File System

    User->>A: "Create a summary file for resumes/resume_john_doe.pdf"
    
    rect rgb(240, 248, 255)
        note over A, LLM: Step 1: Read the resume text
        A->>LLM: Send user prompt + tool schemas
        LLM-->>A: Request Tool Call: read_file("resumes/resume_john_doe.pdf")
        A->>FS: read_file("resumes/resume_john_doe.pdf")
        FS->>Disk: Extract text from PDF
        Disk-->>FS: Raw text content
        FS-->>A: {"status": "success", "content": "John Doe... Python expert...", "metadata": {...}}
    end

    rect rgb(245, 245, 220)
        note over A, LLM: Step 2: Generate summary & Write to disk
        A->>LLM: Feed read_file output into LLM
        LLM-->>A: Request Tool Call: write_file("resumes/resume_john_doe_summary.txt", "Summary of John Doe...")
        A->>FS: write_file("resumes/resume_john_doe_summary.txt", "Summary...")
        FS->>Disk: Write summary text
        Disk-->>FS: Success
        FS-->>A: {"status": "success"}
    end

    A->>LLM: Feed write_file output (success) into LLM
    LLM-->>A: "Successfully created summary file at resumes/resume_john_doe_summary.txt!"
    A-->>User: "Successfully created summary file at resumes/resume_john_doe_summary.txt!"
```

---

## 4. Key Design Decisions

### Direct Function Calling vs. Heavy Frameworks
- **Decision**: Avoid massive orchestration frameworks like LangChain/LlamaIndex if a lightweight standard SDK implementation works. Using direct SDKs (e.g., standard `openai` client or `google-generativeai`) provides better latency, fewer dependency version conflicts, and maximum control over tool dispatching logic.
- **Implementation**: Write a simple runner loop in `llm_file_assistant.py` that maps `tool_calls` by name to functions in `fs_tools.py` dynamically using a dictionary map.

### Parsing Robustness & Format Support
- **PDF Extraction**: Use `pypdf` due to its small dependency footprint and lack of binary system requirements (making it highly portable across Windows/Linux/macOS).
- **DOCX Extraction**: Use `python-docx` as it is the industry standard Python library for reading OpenXML files (`.docx`) safely.
- **Plain Text**: Standardize on `utf-8` encoding but implement fallback codecs like `latin-1` to avoid crashing on older text formats.

### Security and Path Traversal Protection
- **Vulnerability**: If an LLM is asked to run `read_file(filepath="../../../../Windows/System32/drivers/etc/hosts")`, it could expose sensitive system files.
- **Mitigation**: Implement a boundary validation helper in `fs_tools.py`. Ensure all resolved paths are sub-paths of the allowed resumes directory or workspace root, throwing an access denied error if they escape the workspace.

---

## 5. Directory Structure & Layout

The project files will be arranged as follows:

```text
AI Backend/
│
├── resumes/                      # Directory containing candidate resumes (.pdf, .docx, .txt)
│   ├── resume_john_doe.pdf
│   └── resume_jane_smith.docx
│
├── fs_tools.py                   # Core file system tools module (Part A)
├── llm_file_assistant.py         # LLM integration & orchestration script (Part B)
│
├── problemStatement.md           # Requirements and context doc
├── architecture.md               # System design & sequence diagrams (this document)
├── requirements.txt              # Project dependencies list
└── README.md                     # Quickstart & verification guide
```
