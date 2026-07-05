# Evaluation Criteria: Resume File System Assistant

This document outlines the evaluation criteria, verification checklists, and expected behaviors for each of the 4 project implementation phases.

---

## Phase 1: Environment & Setup

### Evaluation Criteria
- **Dependency Sufficiency**: All packages listed in `requirements.txt` must be installable via standard pip commands (`pip install -r requirements.txt`) without compiling native libraries or causing version conflicts.
- **Sample Integrity**: Running `python generate_samples.py` must populate the target directory with real, uncorrupted multi-format resumes (`.pdf`, `.docx`, `.txt`).
- **File System Structure**: The directory layout must conform strictly to the target architecture.

### Verification Checklist
- [x] Run `pip install -r requirements.txt` and verify there are no compilation errors.
- [x] Execute `python generate_samples.py` and confirm that a `resumes/` folder is successfully created.
- [x] Confirm that `resume_john_doe.pdf` is openable by standard PDF viewers and contains the designated text content.
- [x] Confirm that `resume_jane_smith.docx` is a valid OpenXML Word file.
- [x] Confirm that `resume_bob_jones.txt` is encoded in standard readable UTF-8.

---

## Phase 2: Core File Tools (`fs_tools.py`)

### Evaluation Criteria
- **Modular Autonomy**: Each function (`read_file`, `list_files`, `write_file`, `search_in_file`) must operate programmatically and be importable from other python scripts without side-effects.
- **Boundary Restriction**: Path requests that escape the active workspace path must immediately raise a `PermissionError` to secure against path traversal attacks.
- **Parsing Precision**:
  - PDFs must be parsed page-by-page.
  - Word files must extract text from both regular paragraphs and inside nested tables.
  - Text files must fall back to Latin-1 if they contain non-UTF-8 characters.
- **Contextual Search accuracy**: Searches must be case-insensitive, literal, and return matched context strings along with their character index.
- **Auto Directory Creation**: Writing files to nested paths must auto-create parents without error.

### Verification Checklist
- [x] Check that path traversal tests pass (`python -m unittest tests/test_fs_tools.py`).
- [x] Read the PDF resume using `read_file` and verify technical terms like `"Django"` are extracted.
- [x] Read the DOCX resume and verify information in lists or headers is extracted.
- [x] Run `list_files` with extension filters (e.g. `.docx`) and verify only matching files are returned.
- [x] Execute `search_in_file` with keyword `"React"` and verify a list of context snippets is returned.

---

## Phase 3: LLM Integration (`llm_file_assistant.py`)

### Evaluation Criteria
- **Schema Mapping Correctness**: The JSON schemas provided to the LLM must accurately represent the arguments and constraints of our Python APIs.
- **Tool Dispatching Robustness**: The dispatcher must dynamically translate the LLM's requested string names to callable imports from `fs_tools.py`.
- **API Loop Termination**: The agent execution loop must successfully feed tool outcomes back to the LLM context, terminating when there are no more tool calls or when `max_loops = 10` is reached.
- **Graceful Failure**: If the API key is missing or invalid, the console should report a user-friendly configuration warning instead of tracebacks.
- **Console Presentation**: The assistant should print colored, structured indicators describing when a tool is invoked, what parameters were supplied, and the result summary.

### Verification Checklist
- [x] Verify that starting the assistant with `python llm_file_assistant.py` without an API key prints a clean warnings message.
- [x] Enter interactive mode and run the prompt: *"Read resumes/resume_bob_jones.txt"*. Verify that the tool execution is logged and the text is summarized.
- [x] Run the prompt: *"Find candidates with Python experience"*. The console must output a step-by-step trace of `list_files` followed by `search_in_file` or `read_file`.
- [x] Run the prompt: *"Create a summary file for resumes/resume_jane_smith.docx"*. Verify that the assistant reads the file and outputs success after writing `resumes/resume_jane_smith_summary.txt`.

---

## Phase 4: Finalization & Tests

### Evaluation Criteria
- **Automated Coverage**: Unit tests must cover all happy-path and edge-case execution paths in `fs_tools.py` (file not found, traversal attacks, lists, filters, searches).
- **Test Integrity**: Tests must create sandbox environments dynamically (e.g., via `tempfile`) and clean up all temporary directories upon completion.
- **Code Cleanliness**: The project contains zero dead code blocks or unhandled print trace logs.
- **Documentation Adequacy**: The `README.md` must clearly outline installation steps, environment configurations, and execution instructions.

### Verification Checklist
- [x] Run `python -m unittest tests/test_fs_tools.py` and ensure it returns `OK` with zero errors or failures.
- [x] Verify that no temporary files or test folders remain in the workspace after running the unit test suite.
- [x] Read `README.md` to ensure all setup commands are accurate.
