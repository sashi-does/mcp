"""
File Manager MCP Server
Provides tools to create, read, modify, and delete files/directories
in the current working directory.
"""

import os
import shutil
from pathlib import Path
from mcp.server.fastmcp import FastMCP

# Initialize the MCP server
mcp = FastMCP("File Manager")
BASE_DIR = Path("/Users/sashi/Desktop/mcp/workspace").resolve()

def _resolve_path(filename: str) -> Path:
    """Resolve a filename relative to cwd, blocking path traversal."""
    cwd = BASE_DIR
    target = (cwd / filename).resolve()
    if not str(target).startswith(str(cwd)):
        raise ValueError(f"Path '{filename}' escapes the current directory.")
    return target


# ──────────────────────────────────────────────
# 1. CREATE FILE (empty)
# ──────────────────────────────────────────────
@mcp.tool()
def create_file(filename: str) -> str:
    """
    Create an empty file in the current directory.

    Args:
        filename: Name (or relative path) of the file to create.

    Returns:
        Success or error message.
    """
    try:
        path = _resolve_path(filename)
        if path.exists():
            return f"❌ File already exists: {path}"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()
        return f"✅ Created empty file: {path}"
    except Exception as e:
        return f"❌ Error creating file: {e}"


# ──────────────────────────────────────────────
# 2. ADD CONTENT TO FILE
# ──────────────────────────────────────────────
@mcp.tool()
def add_content(filename: str, content: str) -> str:
    """
    Create a file with the given content (overwrites if it already exists).

    Args:
        filename: Name (or relative path) of the file.
        content:  Text content to write into the file.

    Returns:
        Success or error message.
    """
    try:
        path = _resolve_path(filename)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return f"✅ Written {len(content)} characters to: {path}"
    except Exception as e:
        return f"❌ Error writing content: {e}"


# ──────────────────────────────────────────────
# 3. MODIFY / APPEND CONTENT
# ──────────────────────────────────────────────
@mcp.tool()
def modify_content(filename: str, new_content: str, mode: str = "overwrite") -> str:
    """
    Modify an existing file's content.

    Args:
        filename:    Name (or relative path) of the file.
        new_content: Text to write or append.
        mode:        'overwrite' (default) replaces all content;
                     'append' adds to the end.

    Returns:
        Success or error message.
    """
    try:
        path = _resolve_path(filename)
        if not path.exists():
            return f"❌ File not found: {path}"
        if mode == "append":
            with path.open("a", encoding="utf-8") as f:
                f.write(new_content)
            return f"✅ Appended {len(new_content)} characters to: {path}"
        else:
            path.write_text(new_content, encoding="utf-8")
            return f"✅ Overwrote content in: {path}"
    except Exception as e:
        return f"❌ Error modifying file: {e}"


# ──────────────────────────────────────────────
# 4. READ FILE CONTENT
# ──────────────────────────────────────────────
@mcp.tool()
def read_file(filename: str) -> str:
    """
    Read and return the content of a file.

    Args:
        filename: Name (or relative path) of the file.

    Returns:
        File content as a string, or an error message.
    """
    try:
        path = _resolve_path(filename)
        if not path.exists():
            return f"❌ File not found: {path}"
        content = path.read_text(encoding="utf-8")
        return f"📄 Content of '{path}':\n\n{content}"
    except Exception as e:
        return f"❌ Error reading file: {e}"


# ──────────────────────────────────────────────
# 5. DELETE FILE
# ──────────────────────────────────────────────
@mcp.tool()
def delete_file(filename: str) -> str:
    """
    Delete a file from the current directory.

    Args:
        filename: Name (or relative path) of the file to delete.

    Returns:
        Success or error message.
    """
    try:
        path = _resolve_path(filename)
        if not path.exists():
            return f"❌ File not found: {path}"
        if not path.is_file():
            return f"❌ '{path}' is not a file. Use delete_directory for directories."
        path.unlink()
        return f"✅ Deleted file: {path}"
    except Exception as e:
        return f"❌ Error deleting file: {e}"


# ──────────────────────────────────────────────
# 6. DELETE DIRECTORY
# ──────────────────────────────────────────────
@mcp.tool()
def delete_directory(dirname: str, recursive: bool = False) -> str:
    """
    Delete a directory from the current directory.

    Args:
        dirname:   Name (or relative path) of the directory to delete.
        recursive: If True, deletes the directory and all its contents.
                   If False (default), only deletes an empty directory.

    Returns:
        Success or error message.
    """
    try:
        path = _resolve_path(dirname)
        if not path.exists():
            return f"❌ Directory not found: {path}"
        if not path.is_dir():
            return f"❌ '{path}' is not a directory. Use delete_file for files."
        if recursive:
            shutil.rmtree(path)
            return f"✅ Deleted directory (recursive): {path}"
        else:
            path.rmdir()  # Raises if non-empty
            return f"✅ Deleted empty directory: {path}"
    except OSError as e:
        return (
            f"❌ Directory not empty. Use recursive=True to force delete.\n{e}"
        )
    except Exception as e:
        return f"❌ Error deleting directory: {e}"


# ──────────────────────────────────────────────
# 7. LIST DIRECTORY CONTENTS
# ──────────────────────────────────────────────
@mcp.tool()
def list_directory(dirname: str = ".") -> str:
    """
    List the contents of a directory.

    Args:
        dirname: Directory to list (default: current directory '.').

    Returns:
        Formatted list of files and subdirectories.
    """
    try:
        path = _resolve_path(dirname)
        if not path.exists():
            return f"❌ Directory not found: {path}"
        if not path.is_dir():
            return f"❌ '{path}' is not a directory."

        entries = sorted(path.iterdir(), key=lambda p: (p.is_file(), p.name))
        if not entries:
            return f"📂 Directory '{path}' is empty."

        lines = [f"📂 Contents of '{path}':"]
        for entry in entries:
            icon = "📄" if entry.is_file() else "📁"
            size = f"  ({entry.stat().st_size} bytes)" if entry.is_file() else ""
            lines.append(f"  {icon} {entry.name}{size}")
        return "\n".join(lines)
    except Exception as e:
        return f"❌ Error listing directory: {e}"


# ──────────────────────────────────────────────
# ENTRY POINT
# ──────────────────────────────────────────────
if __name__ == "__main__":
    mcp.run()