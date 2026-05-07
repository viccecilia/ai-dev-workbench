from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CODEX_TASK_ROOT = ROOT / "runtime" / "codex_tasks"

EXCLUDED_DIR_PARTS = {
    ".git",
    ".idea",
    ".mypy_cache",
    ".pytest_cache",
    "__pycache__",
    ".venv",
    "venv",
}


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def resolve_workspace_path(path: str | Path) -> Path:
    value = Path(path)
    return value if value.is_absolute() else ROOT / value


def workspace_relative(path: Path, root: Path = ROOT) -> str:
    try:
        return str(path.relative_to(root)).replace("\\", "/")
    except ValueError:
        return str(path).replace("\\", "/")


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}
    return data if isinstance(data, dict) else {}


def should_skip(path: Path, root: Path, round_id: str = "") -> bool:
    try:
        relative = path.relative_to(root)
    except ValueError:
        return True
    parts = set(relative.parts)
    if parts & EXCLUDED_DIR_PARTS:
        return True
    rel = str(relative).replace("\\", "/")
    if round_id and rel.startswith(f"runtime/codex_tasks/{round_id}/"):
        return True
    return False


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_snapshot(root: str | Path = ROOT, round_id: str = "") -> dict[str, Any]:
    workspace = resolve_workspace_path(root)
    files: dict[str, dict[str, Any]] = {}
    for path in workspace.rglob("*"):
        if not path.is_file() or should_skip(path, workspace, round_id=round_id):
            continue
        try:
            stat = path.stat()
            files[workspace_relative(path, workspace)] = {
                "mtime": stat.st_mtime,
                "size": stat.st_size,
                "sha256": file_hash(path),
            }
        except OSError:
            continue
    return {
        "round_id": round_id,
        "root": str(workspace),
        "files_count": len(files),
        "files": files,
        "created_at": now(),
    }


def write_before_snapshot(
    round_id: str,
    root: str | Path = ROOT,
    codex_task_root: str | Path = DEFAULT_CODEX_TASK_ROOT,
) -> dict[str, Any]:
    codex_task_root = resolve_workspace_path(codex_task_root)
    snapshot = build_snapshot(root=root, round_id=round_id)
    output_path = codex_task_root / round_id / "observer" / "BEFORE_SNAPSHOT.json"
    write_json(output_path, snapshot)
    return {**snapshot, "path": str(output_path)}


def compare_snapshots(before: dict[str, Any], after: dict[str, Any], round_id: str) -> dict[str, Any]:
    before_files = before.get("files") if isinstance(before.get("files"), dict) else {}
    after_files = after.get("files") if isinstance(after.get("files"), dict) else {}
    before_paths = set(before_files)
    after_paths = set(after_files)
    created = sorted(after_paths - before_paths)
    deleted = sorted(before_paths - after_paths)
    modified = sorted(
        path
        for path in (before_paths & after_paths)
        if before_files.get(path, {}).get("sha256") != after_files.get(path, {}).get("sha256")
        or before_files.get(path, {}).get("size") != after_files.get(path, {}).get("size")
    )
    changed = sorted(dict.fromkeys([*created, *modified, *deleted]))
    return {
        "round_id": round_id,
        "changed_files": changed,
        "files_changed": changed,
        "created_files": created,
        "modified_files": modified,
        "deleted_files": deleted,
        "scanned_at": now(),
    }


def write_after_changes(
    round_id: str,
    root: str | Path = ROOT,
    codex_task_root: str | Path = DEFAULT_CODEX_TASK_ROOT,
) -> dict[str, Any]:
    codex_task_root = resolve_workspace_path(codex_task_root)
    before_path = codex_task_root / round_id / "observer" / "BEFORE_SNAPSHOT.json"
    before = read_json(before_path)
    after = build_snapshot(root=root, round_id=round_id)
    changes = compare_snapshots(before, after, round_id=round_id)
    output_path = codex_task_root / round_id / "codex_output" / "OBSERVER_FILE_CHANGES.json"
    write_json(output_path, changes)
    return {**changes, "path": str(output_path)}


def main() -> None:
    parser = argparse.ArgumentParser(description="Observe Codex file changes before and after execution.")
    parser.add_argument("--round-id", required=True)
    parser.add_argument("--phase", choices=["before", "after"], required=True)
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--codex-task-root", default=str(DEFAULT_CODEX_TASK_ROOT))
    args = parser.parse_args()

    if args.phase == "before":
        result = write_before_snapshot(args.round_id, root=args.root, codex_task_root=args.codex_task_root)
    else:
        result = write_after_changes(args.round_id, root=args.root, codex_task_root=args.codex_task_root)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
