from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

def ensure_backup_dir(project_root: str | Path) -> Path:
    path = Path(project_root) / ".ai_ide_backups"
    path.mkdir(parents=True, exist_ok=True)
    return path

def backup_file(project_root: str | Path, relative_file: str) -> dict[str, str]:
    root = Path(project_root)
    target = root / relative_file
    backup_dir = ensure_backup_dir(root)
    safe_name = relative_file.replace("/", "__").replace(chr(92), "__")
    backup_path = backup_dir / f"{datetime.now().strftime('%Y%m%d_%H%M%S')}__{safe_name}.bak"

    if target.exists():
        backup_path.write_text(target.read_text(encoding="utf-8", errors="ignore"), encoding="utf-8")
        return {"target": str(target), "backup": str(backup_path), "status": "created"}
    return {"target": str(target), "backup": "", "status": "missing"}

def apply_replace_file_patch(project_root: str | Path, patch: dict[str, Any]) -> dict[str, Any]:
    root = Path(project_root)
    target_file = patch["target_file"]
    new_code = patch["new_code"]
    target_path = root / target_file

    target_path.parent.mkdir(parents=True, exist_ok=True)
    backup_info = backup_file(root, target_file)
    target_path.write_text(new_code, encoding="utf-8")

    return {
        "status": "applied",
        "target_file": target_file,
        "target_path": str(target_path),
        "backup": backup_info,
    }

from pathlib import Path


def rollback_file(project_root, apply_result: dict) -> dict:
    try:
        target = apply_result.get("target") or apply_result.get("target_path") or ""
        backup_info = apply_result.get("backup")

        # 兼容 backup 既可能是字符串，也可能是 dict
        if isinstance(backup_info, dict):
            backup = backup_info.get("backup") or backup_info.get("path") or ""
        else:
            backup = backup_info or ""

        target_path = Path(target)
        backup_path = Path(backup)

        # 防御：backup 不能为空，不能是目录
        if not backup or str(backup).strip() in {"", "."}:
            return {
                "ok": False,
                "reason": "invalid_backup_path",
                "target": str(target_path),
                "backup": str(backup),
            }

        if not backup_path.exists():
            return {
                "ok": False,
                "reason": "backup_not_found",
                "target": str(target_path),
                "backup": str(backup_path),
            }

        if backup_path.is_dir():
            return {
                "ok": False,
                "reason": "backup_is_directory",
                "target": str(target_path),
                "backup": str(backup_path),
            }

        target_path.write_text(
            backup_path.read_text(encoding="utf-8", errors="ignore"),
            encoding="utf-8"
        )

        return {
            "ok": True,
            "target": str(target_path),
            "backup": str(backup_path),
        }

    except Exception as e:
        return {
            "ok": False,
            "reason": "rollback_exception",
            "error": str(e),
            "apply_result": apply_result,
        }