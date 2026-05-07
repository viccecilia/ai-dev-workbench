from __future__ import annotations

import subprocess
import sys
from pathlib import Path

def syntax_check_python_file(project_root: str | Path, relative_file: str) -> dict:
    root = Path(project_root)
    target = root / relative_file
    if not target.exists():
        return {"ok": False, "stage": "syntax", "reason": "file_not_found", "file": str(target)}

    cmd = [sys.executable, "-m", "py_compile", str(target)]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return {
        "ok": result.returncode == 0,
        "stage": "syntax",
        "command": " ".join(cmd),
        "returncode": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
        "file": str(target),
    }

def run_custom_command(project_root: str | Path, command: str) -> dict:
    root = Path(project_root)
    result = subprocess.run(
        command,
        cwd=str(root),
        shell=True,
        capture_output=True,
        text=True,
    )
    return {
        "ok": result.returncode == 0,
        "stage": "custom_command",
        "command": command,
        "returncode": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
        "cwd": str(root),
    }
