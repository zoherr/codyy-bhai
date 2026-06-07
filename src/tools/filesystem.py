import os
import subprocess
from pathlib import Path
from langchain_core.tools import tool


PROJECT_ROOT = os.getenv("PROJECT_ROOT", ".")


@tool
def list_directory(path: str = ".") -> str:
    """List files and folders in a directory."""
    target = Path(PROJECT_ROOT) / path
    if not target.exists():
        return f"Path does not exist: {path}"
    entries = []
    for entry in sorted(target.iterdir()):
        prefix = "[DIR]" if entry.is_dir() else "[FILE]"
        entries.append(f"{prefix} {entry.name}")
    return "\n".join(entries) if entries else "Empty directory"


@tool
def read_file(filepath: str) -> str:
    """Read contents of a file."""
    target = Path(PROJECT_ROOT) / filepath
    if not target.exists():
        return f"File not found: {filepath}"
    try:
        return target.read_text(encoding="utf-8")
    except Exception as e:
        return f"Error reading file: {e}"


@tool
def write_file(filepath: str, content: str) -> str:
    """Write content to a file."""
    target = Path(PROJECT_ROOT) / filepath
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        target.write_text(content, encoding="utf-8")
        return f"Successfully wrote to {filepath}"
    except Exception as e:
        return f"Error writing file: {e}"


@tool
def run_command(command: str) -> str:
    """Run a shell command and return output."""
    allowed_prefixes = ("php artisan", "npm run", "python -m pytest", "pytest", "npm test")
    if not any(command.startswith(p) for p in allowed_prefixes):
        return f"Command not allowed: {command}"
    try:
        result = subprocess.run(
            command,
            shell=True,
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=120,
        )
        output = result.stdout + result.stderr
        return output if output else "Command completed with no output"
    except subprocess.TimeoutExpired:
        return "Command timed out after 120 seconds"
    except Exception as e:
        return f"Error running command: {e}"


@tool
def search_in_files(pattern: str, directory: str = ".") -> str:
    """Search for a pattern across all files in a directory."""
    target = Path(PROJECT_ROOT) / directory
    matches = []
    for file in target.rglob("*"):
        if file.is_file() and not any(p in file.parts for p in [".git", "node_modules", "__pycache__", "vendor"]):
            try:
                content = file.read_text(encoding="utf-8", errors="ignore")
                if pattern.lower() in content.lower():
                    lines = content.splitlines()
                    for i, line in enumerate(lines):
                        if pattern.lower() in line.lower():
                            matches.append(f"{file.relative_to(PROJECT_ROOT)}:{i+1}: {line.strip()}")
            except Exception:
                continue
    return "\n".join(matches[:50]) if matches else f"No matches found for: {pattern}"


filesystem_tools = [list_directory, read_file, write_file, run_command, search_in_files]