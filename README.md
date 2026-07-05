# AI-Powered Resume File System Assistant

An intelligent, natural language command-line assistant that parses, lists, searches, and summarizes candidate resumes (`.pdf`, `.docx`, `.txt`) using a tool-augmented Large Language Model (LLM) agent.

---

## Features

- **Multi-Format Resume Ingestion**: Programmatic, high-fidelity parsers for PDF (`pypdf`), DOCX (`python-docx`), and plain text (`UTF-8` and `Latin-1` encodings).
- **Intelligent Keyword Search**: Case-insensitive text scanning that extracts occurrences along with descriptive, surrounding context blocks.
- **Directory Traversal Security**: Strict path boundary validation on all filesystem operations to prevent directory traversal exploits.
- **Tool-Augmented LLM Agent Loop**: Uses OpenAI function/tool calling to dynamically list folders, read content, write files, and search terms to fulfill complex user commands.
- **Dynamic Terminal Modes**: Supports both single-command executions via CLI arguments and an interactive recruiter chat terminal.

---

## Installation & Setup

### 1. Clone & Navigate
Navigate to your project directory:
```bash
cd "AI Backend"
```

### 2. Install Dependencies
Install all required libraries via `pip`:
```bash
pip install -r requirements.txt
```

### 3. Set Groq API Credentials
You need an active Groq API Key to run the assistant. Create a file named `.env` in the root folder, or set it directly in your command line shell.

**Using a `.env` file (Recommended)**:
Create a `.env` file in the root directory:
```env
GROQ_API_KEY=your-api-key-here
```

**Using the terminal (Alternative)**:
- **Windows Command Prompt**:
  ```cmd
  set GROQ_API_KEY=your_actual_key_here
  ```
- **PowerShell**:
  ```powershell
  $env:GROQ_API_KEY="your_actual_key_here"
  ```
- **Bash (Linux/macOS)**:
  ```bash
  export GROQ_API_KEY="your_actual_key_here"
  ```

---

## How to Run

### Generate Mock Resumes
To immediately test the assistant with pre-populated, formatted resumes, run the sample generator script:
```bash
python generate_samples.py
```
This will automatically create a `resumes/` folder containing three sample candidate resumes:
- `resume_john_doe.pdf` (Backend Developer - Python, Django, SQL)
- `resume_jane_smith.docx` (Full Stack Engineer - React, Node, JS/TS)
- `resume_bob_jones.txt` (Backend Developer - Java, Spring Boot, microservices)

---

### Run in Single Query Mode
Pass the natural language question directly as command-line arguments:
```bash
python llm_file_assistant.py "Find resumes mentioning Python experience"
```

---

### Run in Interactive Chat Mode
Run the script without arguments to enter the dedicated interactive chat terminal:
```bash
python llm_file_assistant.py
```

Inside the interactive chat, type your requests freely:
```text
recruiter@assistant> Read all resumes in the resumes folder
recruiter@assistant> Find candidates with React and TypeScript skills
recruiter@assistant> Create a summary file for resumes/resume_john_doe.pdf
recruiter@assistant> exit
```

---

## Verification & Architecture

### Core File System Module (`fs_tools.py`)
Exposes programmatic Python APIs:
- `read_file(filepath)`: Validates paths, parses file suffixes (.pdf/.docx/.txt), returns extracted content & file statistics.
- `list_files(directory, extension)`: Lists directory contents filtered by file type.
- `write_file(filepath, content)`: Creates parent folders and writes files safely.
- `search_in_file(filepath, keyword)`: Case-insensitive keyword scanning with precise 100-character context windowing.

### Automated Testing
Run the comprehensive test suite to verify file utilities and security checks:
```bash
python -m unittest tests/test_fs_tools.py
```
