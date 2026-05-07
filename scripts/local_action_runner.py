import json
import shutil
import sys
from datetime import datetime
from pathlib import Path
import hashlib



ROOT = Path(__file__).resolve().parents[1]

ALLOWED_EXACT = {
    "ui/workbench_control_room.py",
    "scripts/execution_engine_switch.py",
    "scripts/tool_call_action_applier.py",
    "scripts/test_tool_call_action_applier.py",
    "scripts/test_local_action_runner_write.py",
}

ALLOWED_PREFIXES = (
    "runtime/",
    "scripts/",
    "memory/methodology/",
    "memory/lessons/",
    "memory/skills/",
    "memory/external_knowledge/",
    "memory/failed_experiments/",
    "memory/product_patterns/",
)

FORBIDDEN_PARTS = (
    ".env",
    "secret",
    "secrets",
    "api_key",
    "apikey",
    "token",
    "password",
    "credential",
    "credentials",
    "database",
    "auth",
    "backend",
    "production",
    "prod",
    "deploy",
)


def _json(data: dict) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2))


def _rel_path(path_text: str) -> str:
    p = Path(path_text)
    if p.is_absolute():
        try:
            return p.resolve().relative_to(ROOT).as_posix()
        except ValueError:
            return "__outside_root__"
    return p.as_posix().replace("\\", "/")


def _is_allowed(path_text: str, write: bool = False) -> tuple[bool, str]:
    rel = _rel_path(path_text)
    lower = rel.lower()

    if rel == "__outside_root__":
        return False, "path outside project root"

    if ".." in Path(rel).parts:
        return False, "parent traversal is not allowed"

    for part in FORBIDDEN_PARTS:
        if part in lower:
            return False, f"forbidden path keyword: {part}"

    if rel in ALLOWED_EXACT:
        return True, "allowed exact file"

    if any(rel.startswith(prefix) for prefix in ALLOWED_PREFIXES):
        return True, "allowed prefix"

    return False, "path is not in allowed scope"


def _sha256_file(path: Path) -> str | None:
    if not path.exists() or not path.is_file():
        return None
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read_file(path_text: str) -> None:
    ok, reason = _is_allowed(path_text, write=False)
    if not ok:
        _json({"ok": False, "action": "read_file", "path": path_text, "error": reason})
        return

    path = ROOT / _rel_path(path_text)
    if not path.exists() or not path.is_file():
        _json({"ok": False, "action": "read_file", "path": path_text, "error": "file not found"})
        return

    _json({
        "ok": True,
        "action": "read_file",
        "path": _rel_path(path_text),
        "content": path.read_text(encoding="utf-8"),
    })


def list_dir(path_text: str) -> None:
    ok, reason = _is_allowed(path_text, write=False)
    if not ok:
        _json({"ok": False, "action": "list_dir", "path": path_text, "error": reason})
        return

    path = ROOT / _rel_path(path_text)
    if not path.exists() or not path.is_dir():
        _json({"ok": False, "action": "list_dir", "path": path_text, "error": "directory not found"})
        return

    items = []
    for child in sorted(path.iterdir(), key=lambda x: x.name.lower()):
        items.append({
            "name": child.name,
            "path": child.relative_to(ROOT).as_posix(),
            "type": "dir" if child.is_dir() else "file",
        })

    _json({"ok": True, "action": "list_dir", "path": _rel_path(path_text), "items": items})


def file_exists(path_text: str) -> None:
    ok, reason = _is_allowed(path_text, write=False)
    if not ok:
        _json({"ok": False, "action": "file_exists", "path": path_text, "error": reason})
        return

    path = ROOT / _rel_path(path_text)
    _json({
        "ok": True,
        "action": "file_exists",
        "path": _rel_path(path_text),
        "exists": path.exists(),
        "is_file": path.is_file(),
        "is_dir": path.is_dir(),
    })


def backup_file(path_text: str, task_id: str) -> None:
    ok, reason = _is_allowed(path_text, write=False)
    if not ok:
        _json({"ok": False, "action": "backup_file", "path": path_text, "error": reason})
        return

    source = ROOT / _rel_path(path_text)
    if not source.exists() or not source.is_file():
        _json({"ok": False, "action": "backup_file", "path": path_text, "error": "file not found"})
        return

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = ROOT / "runtime" / "backups" / task_id / timestamp / _rel_path(path_text)
    backup_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, backup_path)

    _json({
        "ok": True,
        "action": "backup_file",
        "path": _rel_path(path_text),
        "backup_path": backup_path.relative_to(ROOT).as_posix(),
    })


def write_file(path_text: str, content: str, mode: str = "safe", task_id: str = "manual_core_change") -> None:
    rel = _rel_path(path_text)

    if mode not in {"safe", "controlled", "core"}:
        _json({"ok": False, "action": "write_file", "path": path_text, "error": f"invalid mode: {mode}"})
        return

    ok, reason = _is_allowed(path_text, write=True)

    if not ok and mode == "core":
        if rel.startswith("scripts/") and rel.endswith(".py"):
            ok, reason = True, "core mode allows scripts/*.py"
        elif rel.startswith("ui/") and rel.endswith(".py"):
            ok, reason = True, "core mode allows ui/*.py"
        elif rel.startswith("runtime/") and rel.endswith(".py"):
            ok, reason = True, "core mode allows runtime/*.py"

    if not ok:
        _json({"ok": False, "action": "write_file", "path": path_text, "error": reason, "mode": mode})
        return

    path = ROOT / rel
    before_hash = _sha256_file(path)
    backup_rel = None

    if mode == "core" and path.exists() and path.is_file():
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = ROOT / "runtime" / "backups" / task_id / timestamp / rel
        backup_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, backup_path)
        backup_rel = backup_path.relative_to(ROOT).as_posix()

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")

    after_hash = _sha256_file(path)
    verified_exists = path.exists() and path.is_file()

    if mode == "core":
        report_path = ROOT / "runtime" / "action_apply" / "CORE_CHANGE_REPORT.json"
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report = {
            "task_id": task_id,
            "mode": mode,
            "changed_files": [rel],
            "backup_paths": [backup_rel] if backup_rel else [],
            "before_hash": {rel: before_hash},
            "after_hash": {rel: after_hash},
            "verified_exists": verified_exists,
        }
        report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    _json({
        "ok": True,
        "action": "write_file",
        "path": rel,
        "bytes": len(content.encode("utf-8")),
        "mode": mode,
        "backup_path": backup_rel,
        "before_hash": before_hash,
        "after_hash": after_hash,
        "verified_exists": verified_exists,
    })


def main() -> None:
    if len(sys.argv) < 3:
        _json({
            "ok": False,
            "error": "usage: python scripts/local_action_runner.py <action> <path> [content_or_task_id]",
            "actions": ["read_file", "write_file", "backup_file", "list_dir", "file_exists"],
        })
        return

    action = sys.argv[1]
    path_text = sys.argv[2]

    if action == "read_file":
        read_file(path_text)
    elif action == "list_dir":
        list_dir(path_text)
    elif action == "file_exists":
        file_exists(path_text)
    elif action == "backup_file":
        task_id = sys.argv[3] if len(sys.argv) >= 4 else "manual_backup"
        backup_file(path_text, task_id)
    elif action == "write_file":
        if len(sys.argv) < 4:
            _json({"ok": False, "action": "write_file", "error": "missing content argument"})
            return

        mode = "safe"
        task_id = "manual_core_change"

        extra_args = sys.argv[4:]
        if "--mode" in extra_args:
            i = extra_args.index("--mode")
            if i + 1 < len(extra_args):
                mode = extra_args[i + 1]

        if "--task-id" in extra_args:
            i = extra_args.index("--task-id")
            if i + 1 < len(extra_args):
                task_id = extra_args[i + 1]

        write_file(path_text, sys.argv[3], mode=mode, task_id=task_id)
    else:
        _json({"ok": False, "error": f"unknown action: {action}"})


if __name__ == "__main__":
    main()