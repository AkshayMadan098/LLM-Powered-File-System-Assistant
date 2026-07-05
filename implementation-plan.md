# Implementation Plan: AI-Powered Resume File System Assistant

This document outlines the detailed, phase-wise implementation plan for building the Resume File System Assistant.

## Goal Description
Implement a robust, modular CLI assistant that parses resumes in multiple formats (.pdf, .docx, .txt), performs case-insensitive text search with matching contexts, and leverages an LLM to orchestrate execution, query candidate information, and generate candidate summaries.

---

## 1. Phase-Wise Implementation Roadmap

We will divide the build process into **4 logical phases**:

```
┌─────────────────────────────────┐
│ Phase 1: Environment & Setup    │
│ - requirements.txt & Samples    │
└────────────────┬────────────────┘
                 │
                 ▼
┌─────────────────────────────────┐
│ Phase 2: Core File Tools        │
│ - fs_tools.py (PDF, DOCX, TXT)  │
└────────────────┬────────────────┘
                 │
                 ▼
┌─────────────────────────────────┐
│ Phase 3: LLM Integration        │
│ - OpenAI Tool Calling & CLI     │
└────────────────┬────────────────┘
                 │
                 ▼
┌─────────────────────────────────┐
│ Phase 4: Finalization & Tests   │
│ - Unit Tests & README           │
└─────────────────────────────────┘
```

---

### Phase 1: Environment & Setup
This phase establishes the structural foundation and verifies the parsing libraries in the runtime.
1. **Define Dependencies (`requirements.txt`)**:
   - `pypdf`: Pure-python PDF text extraction without system binaries.
   - `python-docx`: Programmatic OpenXML parser for reading Word Documents (.docx).
   - `openai`: Main package for GPT tool integration.
   - `python-dotenv`: Environment variable loader for api key security.
   - `reportlab`: Programmatic canvas utility to build sample PDFs.
2. **Setup Mock Resume Folders (`resumes/`)**:
   - Create directories programmatically.
   - Build a sample generator script `generate_samples.py` using `docx` and `reportlab` to write target resumes:
     - `resumes/resume_john_doe.pdf` (Backend Specialist)
     - `resumes/resume_jane_smith.docx` (Frontend Developer)
     - `resumes/resume_bob_jones.txt` (Java Backend Developer)

### Phase 2: Core File Tools (`fs_tools.py`)
Develop the programmatic backend utility script.
1. **Path Boundary Validator (`_validate_path`)**:
   - Compares target inputs against workspace boundaries via standard path resolution.
   - Prevents `../` directory traversal vulnerabilities and restricts operations strictly inside the approved root directory.
2. **File Readers**:
   - PDF Reader: Opens and parses page-by-page streams.
   - DOCX Reader: Extracts paragraph and table structures.
   - TXT Reader: Reads streams using `utf-8` with fallback to `latin-1` encodings.
3. **Core Functions API**:
   - `read_file(filepath)`: Validates path safety, determines suffix parser, and responds with a structured JSON format containing text contents and metadata stats.
   - `list_files(directory, extension)`: Iterates folders filtering files matching specified extension.
   - `write_file(filepath, content)`: Ensures parents exist and writes summary content safely to storage.
   - `search_in_file(filepath, keyword)`: Scans extracted file text, locates occurrences, and formats matching context windows of 100 characters before and after the query term.

### Phase 3: LLM Integration (`llm_file_assistant.py`)
Establish the intelligent reasoning agent interface.
1. **Tool Binding Definitions**:
   - Bind `list_files`, `read_file`, `write_file`, and `search_in_file` using standard OpenAI JSON schemas.
2. **Agent Event Dispatcher**:
   - Directs the LLM's requested `tool_calls` dynamically using a Python lookup dictionary map.
3. **Conversational Agent Loop**:
   - Feeds conversational history, active system prompts, and tool results recursively to the OpenAI completions endpoint.
   - Handles agent execution until the model emits the final textual response.
4. **Terminal User Interface**:
   - Hosts a CLI running both inline execution strings and interactive loops with rich status indicators.

### Phase 4: Finalization & Verification
1. **Test Suite Implementation (`tests/test_fs_tools.py`)**:
   - Writes test scripts using Python's `unittest` framework.
   - Validates path safety exceptions, custom filters, file parsing logic, and search windows.
2. **Documentation (`README.md`)**:
   - Outlines configuration instructions, dependency setup, and usage examples.

---

## 2. Verification Plan

### Automated Verification
We will run automated unit tests:
```bash
python -m unittest tests/test_fs_tools.py
```
Expected output:
```text
Ran 6 tests in 0.034s
OK
```

### Manual Integration Scenarios
1. **List Resumes**:
   - Prompt: *"Read all resumes in the resumes folder"*
   - Verification: Verify agent invokes `list_files` followed by reading them and summarising files.
2. **Search Resume Contents**:
   - Prompt: *"Find resumes mentioning Python experience"*
   - Verification: Confirm agent uses `search_in_file` or `read_file` to filter profiles.
3. **Generate Summary**:
   - Prompt: *"Create a summary file for resumes/resume_john_doe.pdf"*
   - Verification: Verify agent reads the file, formats summary, and uses `write_file` to save it locally.
