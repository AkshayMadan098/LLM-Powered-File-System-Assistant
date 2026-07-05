# Edge Cases and Mitigation Strategies: Resume File System Assistant

This document outlines the potential technical edge cases, security vulnerabilities, and conversational failure points for the AI-Powered Resume File System Assistant, along with their implemented or recommended mitigation strategies.

---

## 1. Core File System Tools (`fs_tools.py`)

### A. Directory Traversal (Security Edge Case)
- **The Risk**: A user or a hijacked LLM might supply path arguments escaping the workspace bounds (e.g., `read_file(filepath="../../../../etc/passwd")` or `write_file(filepath="../../sys_file.bat", content="...")`).
- **Mitigation**: Implemented `_validate_path` using Python's `pathlib.Path.resolve()`. This resolves all symlinks, relative segments (`..`), and normalizes slashes. It compares the resulting absolute path with the workspace root directory. Any attempt to access paths outside this root raises a secure `PermissionError`, returned as `{"status": "error", "message": "Access Denied..."}`.

### B. File Formatting and Parsing Anomalies
- **Edge Case 1: Corrupted or Password-Protected PDFs**
  - *Risk*: Standard PDF readers will throw parsing exceptions when opening corrupt streams or files requiring a decryption password, crashing the thread.
  - *Mitigation*: Wrapped `pypdf` reading inside a broad `try-except` block. Corrupt files gracefully return a structured error status `{"status": "error", "message": "Failed to read file: [Error Detail]"}` rather than propagating a crash.
- **Edge Case 2: Multi-page Table Extraction in DOCX**
  - *Risk*: Standard paragraph parsers completely ignore text enclosed in tables.
  - *Mitigation*: Our DOCX reader splits extraction into paragraph iteration AND grid table iteration. It flattens table grid rows into pipe-separated strings (`Cell 1 | Cell 2`) to ensure candidate details locked inside tables are extracted cleanly.
- **Edge Case 3: Character Encoding Failures in Plain Text**
  - *Risk*: A `.txt` file created in non-UTF-8 encodings (like `latin-1` or `cp1252` on older Windows machines) throws a `UnicodeDecodeError` when read as standard UTF-8.
  - *Mitigation*: Standardized text parsing to try `utf-8` decoding first. On failure, it falls back to `latin-1` encoding, ensuring raw bytes are safely mapped to characters without raising decode exceptions.
- **Edge Case 4: Completely Empty Files**
  - *Risk*: Resumes containing zero characters or images-only PDFs.
  - *Mitigation*: Parsers return `{"status": "success", "content": ""}`. The metadata block reports size correctly, and the LLM receives an empty text block, allowing it to respond naturally (e.g., *"This file appears to have no readable text"*).

### C. Search Keyword Anomalies
- **Edge Case 1: Empty Keywords or White Spaces Only**
  - *Mitigation*: `search_in_file` checks for empty strings first, returning `{"status": "error", "message": "Search keyword cannot be empty."}`.
- **Edge Case 2: Words at Slicing Boundaries**
  - *Risk*: If a search term is found at the very beginning (index 0) or end of the document, context extraction could raise an `IndexError` due to out-of-bound string slicing.
  - *Mitigation*: Applied boundary constraints: `context_start = max(0, idx - 100)` and `context_end = min(len(content), idx + len(keyword) + 100)`, securing safe string boundary slices.
- **Edge Case 3: Regex / Special Characters**
  - *Risk*: Searching keywords like `C++`, `C#`, or `Node.js` that contain symbols which could disrupt regex parsing.
  - *Mitigation*: Implemented keyword search using literal case-insensitive substring search (`.find()`) instead of raw regex search.

---

## 2. LLM Orchestration (`llm_file_assistant.py`)

### A. Missing Credentials
- **The Risk**: Users running the script without defining `OPENAI_API_KEY` will trigger severe API authentication crashes.
- **Mitigation**: Implemented an immediate configuration check inside `llm_file_assistant.py` that outputs a warning message rather than throwing Python traceback exceptions, explaining how to set up `.env` files.

### B. Context Window Overflow
- **The Risk**: Recruiters issuing commands like *"Read all resumes"* in a folder of fifty 2MB PDF resumes. This will saturate the LLM's input context window, generating high token costs or causing model timeout failures.
- **Mitigation**: 
  - Standardized search-first commands. For keyword queries, the agent first scans files via `search_in_file` (which returns only small 200-char context snippets to the LLM) rather than feeding whole resume texts to the context.
  - Recommended adding file size or truncation limits in future releases if the target directory scales massively.

### C. LLM Infinite Tool Loops
- **The Risk**: The LLM gets trapped in an execution loop (e.g. calling `list_files`, receiving a directory error, then repeatedly calling `list_files` in hopes of a different result).
- **Mitigation**: Enforced a `max_loops = 10` counter inside the agent completion thread. If the loop exceeds 10 consecutive iterations without returning a final response, the loop breaks with a warning.

### D. Out-of-Domain User Queries
- **The Risk**: Recruiter asking unrelated questions (e.g., *"How do I bake a cake?"* or *"Generate code for an app"*).
- **Mitigation**: The system prompt forces the agent to assess if any filesystem tool is needed. If none are required, the model answers directly using its parametric knowledge without triggering any tool calls.
