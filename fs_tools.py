import os
import datetime
from pathlib import Path
import pypdf
import docx

def _validate_path(filepath: str, allowed_root: str = None) -> Path:
    """
    Validates that the given filepath lies within the allowed root directory to prevent
    directory traversal security vulnerabilities.
    
    Args:
        filepath (str): The target path to validate.
        allowed_root (str, optional): The allowed base directory. Defaults to current working directory.
        
    Returns:
        Path: The resolved absolute Path object.
        
    Raises:
        PermissionError: If the path escapes the allowed root.
    """
    if allowed_root is None:
        allowed_root = os.getcwd()
        
    root_path = Path(allowed_root).resolve()
    target_path = Path(filepath).resolve()
    
    # Check if target_path is a sub-path of root_path
    # using commonpath to securely match prefix
    try:
        common = os.path.commonpath([str(root_path), str(target_path)])
        if common != str(root_path):
            raise PermissionError(f"Access Denied: Path '{filepath}' escapes the allowed root '{allowed_root}'.")
    except ValueError:
        # Occurs if paths are on different drives on Windows
        raise PermissionError(f"Access Denied: Path '{filepath}' resides on a different drive than root '{allowed_root}'.")
        
    return target_path

def _read_pdf(path: Path) -> str:
    """Extracts raw text content from a PDF file."""
    text_content = []
    with open(path, "rb") as f:
        reader = pypdf.PdfReader(f)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text_content.append(page_text)
    return "\n".join(text_content)

def _read_docx(path: Path) -> str:
    """Extracts raw text content from a DOCX file, including tables and paragraphs."""
    doc = docx.Document(path)
    text_content = []
    
    # 1. Read paragraph texts
    for para in doc.paragraphs:
        if para.text.strip():
            text_content.append(para.text)
            
    # 2. Read table cell texts
    for table in doc.tables:
        for row in table.rows:
            row_text = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if row_text:
                text_content.append(" | ".join(row_text))
                
    return "\n".join(text_content)

def _read_txt(path: Path) -> str:
    """Extracts text from plain text files, attempting UTF-8 first and falling back to Latin-1."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except UnicodeDecodeError:
        with open(path, "r", encoding="latin-1") as f:
            return f.read()

def read_file(filepath: str) -> dict:
    """
    Read resume files (.pdf, .txt, .docx), extract text content, and return structured response.
    
    Args:
        filepath (str): Path to the target resume file.
        
    Returns:
        dict: A structured dictionary representing execution status, content, and metadata.
    """
    try:
        # Resolve and validate path to prevent directory traversal
        target_path = _validate_path(filepath)
        
        if not target_path.exists():
            return {
                "status": "error",
                "message": f"File not found: {filepath}"
            }
            
        if not target_path.is_file():
            return {
                "status": "error",
                "message": f"Target is not a file: {filepath}"
            }
            
        suffix = target_path.suffix.lower()
        
        # Ingest text based on file format
        if suffix == ".pdf":
            content = _read_pdf(target_path)
        elif suffix == ".docx":
            content = _read_docx(target_path)
        elif suffix in [".txt", ".md"]:
            content = _read_txt(target_path)
        else:
            return {
                "status": "error",
                "message": f"Unsupported file extension: '{suffix}'. Supported formats are: .pdf, .docx, .txt, .md"
            }
            
        # Get file metadata
        stats = target_path.stat()
        metadata = {
            "name": target_path.name,
            "size_bytes": stats.st_size,
            "modified_date": datetime.datetime.fromtimestamp(stats.st_mtime).isoformat(),
            "extension": suffix
        }
        
        return {
            "status": "success",
            "content": content,
            "metadata": metadata
        }
        
    except PermissionError as pe:
        return {
            "status": "error",
            "message": str(pe)
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to read file: {str(e)}"
        }

def list_files(directory: str, extension: str = None) -> list:
    """
    List all files in a directory, optionally filtered by extension.
    
    Args:
        directory (str): The target directory to scan.
        extension (str, optional): File extension to filter by (e.g. '.pdf', 'txt'). Case-insensitive.
        
    Returns:
        list: A list of dictionaries, each containing metadata for matching files.
    """
    try:
        target_dir = _validate_path(directory)
        
        if not target_dir.exists() or not target_dir.is_dir():
            return []
            
        # Normalize extension filter if provided
        if extension:
            ext_filter = extension.lower()
            if not ext_filter.startswith("."):
                ext_filter = f".{ext_filter}"
        else:
            ext_filter = None
            
        files_metadata = []
        for item in target_dir.iterdir():
            if item.is_file():
                suffix = item.suffix.lower()
                
                # Apply filter
                if ext_filter and suffix != ext_filter:
                    continue
                    
                stats = item.stat()
                files_metadata.append({
                    "name": item.name,
                    "size_bytes": stats.st_size,
                    "modified_date": datetime.datetime.fromtimestamp(stats.st_mtime).isoformat(),
                    "filepath": str(item)
                })
                
        return files_metadata
        
    except Exception as e:
        print(f"Error listing files in '{directory}': {e}")
        return []

def write_file(filepath: str, content: str) -> dict:
    """
    Write text content to a file. Automatically creates any parent directories if they don't exist.
    
    Args:
        filepath (str): The target filepath to write to.
        content (str): The string content to write.
        
    Returns:
        dict: A structured dictionary indicating success/failure status.
    """
    try:
        target_path = _validate_path(filepath)
        
        # Automatically create missing parent directories
        target_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Write content
        with open(target_path, "w", encoding="utf-8") as f:
            f.write(content)
            
        return {
            "status": "success",
            "filepath": str(target_path),
            "size_bytes": target_path.stat().st_size
        }
        
    except PermissionError as pe:
        return {
            "status": "error",
            "message": str(pe)
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to write file: {str(e)}"
        }

def search_in_file(filepath: str, keyword: str) -> dict:
    """
    Search for keywords in the file content. Case-insensitive search that returns matching
    occurrences with their surrounding text context.
    
    Args:
        filepath (str): Path to the target file.
        keyword (str): The search term to find.
        
    Returns:
        dict: A dictionary containing matches with surrounding context and count.
    """
    try:
        # First read the file content using our read_file tool
        read_result = read_file(filepath)
        if read_result["status"] == "error":
            return read_result
            
        content = read_result["content"]
        lower_content = content.lower()
        lower_keyword = keyword.lower()
        
        if not lower_keyword:
            return {
                "status": "error",
                "message": "Search keyword cannot be empty."
            }
            
        matches = []
        start_idx = 0
        
        while True:
            idx = lower_content.find(lower_keyword, start_idx)
            if idx == -1:
                break
                
            # Extract surrounding context (100 characters before, 100 after)
            context_start = max(0, idx - 100)
            context_end = min(len(content), idx + len(keyword) + 100)
            
            snippet = content[context_start:context_end]
            
            # Format surrounding context
            prefix = "..." if context_start > 0 else ""
            suffix = "..." if context_end < len(content) else ""
            formatted_context = f"{prefix}{snippet}{suffix}".replace("\n", " ")
            
            matches.append({
                "index": idx,
                "context": formatted_context
            })
            
            # Advance search cursor past current match
            start_idx = idx + len(keyword)
            
        return {
            "status": "success",
            "filepath": filepath,
            "keyword": keyword,
            "match_count": len(matches),
            "matches": matches
        }
        
    except Exception as e:
        return {
            "status": "error",
            "message": f"Keyword search failed: {str(e)}"
        }
