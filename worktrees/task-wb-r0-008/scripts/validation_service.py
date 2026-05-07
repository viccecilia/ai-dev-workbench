from __future__ import annotations

import py_compile
from pathlib import Path

def validate_python_file(project_root: str | Path, relative_file: str) -> dict:
    root = Path(project_root)
    target = root / relative_file
    if not target.exists():
        return {"ok": False, "reason": "file_not_found", "file": str(target)}

    try:
        py_compile.compile(str(target), doraise=True)
        return {"ok": True, "file": str(target), "reason": "syntax_ok"}
    except Exception as e:
        return {"ok": False, "file": str(target), "reason": str(e)}
