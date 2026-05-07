from __future__ import annotations

import argparse
import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in __import__("sys").path:
    __import__("sys").path.insert(0, str(ROOT))

from scripts.local_action_registry import (
    DEFAULT_ALLOWED_ROOTS,
    load_action_package,
    resolve_workspace_path,
    validate_action_package,
)


DEFAULT_EXECUTION_ROOT = ROOT / "runtime" / "execution_engine"
DEFAULT_OBSERVER_DIR = ROOT / "runtime" / "observer"


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def is_relative_to(path: Path, parent: Path) -> bool:
    try:
        path.resolve().relative_to(parent.resolve())
    except ValueError:
        return False
    return True


def workspace_relative(path: Path) -> str:
    return str(path.relative_to(ROOT)) if is_relative_to(path, ROOT) else str(path)


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {"value": data}


def update_json_path(data: dict[str, Any], json_path: str, value: Any) -> None:
    parts = [part for part in json_path.split(".") if part]
    if not parts:
        raise ValueError("json_path must contain at least one key")

    current: dict[str, Any] = data
    for part in parts[:-1]:
        child = current.get(part)
        if not isinstance(child, dict):
            child = {}
            current[part] = child
        current = child
    current[parts[-1]] = value


def execute_action(action: dict[str, Any]) -> str:
    action_type = action["action_type"]

    if action_type in {"write_file", "append_file"}:
        target = resolve_workspace_path(action["target_path"])
        text = str(action.get("content", ""))
        target.parent.mkdir(parents=True, exist_ok=True)
        if action_type == "write_file":
            target.write_text(text, encoding="utf-8")
        else:
            with target.open("a", encoding="utf-8") as handle:
                handle.write(text)
        return workspace_relative(target)

    if action_type == "copy_file":
        source = resolve_workspace_path(action["source_path"])
        target = resolve_workspace_path(action["target_path"])
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        return workspace_relative(target)

    if action_type == "update_json_value":
        target = resolve_workspace_path(action["target_path"])
        data = read_json(target)
        update_json_path(data, str(action["json_path"]), action.get("value"))
        write_json(target, data)
        return workspace_relative(target)

    raise ValueError(f"unsupported action_type: {action_type}")


def build_api_response(result: dict[str, Any]) -> str:
    files = result.get("files_changed") or []
    files_text = "\n".join(f"- `{item}`" for item in files) if files else "- No files changed."
    actions = result.get("actions_executed") or []
    actions_text = "\n".join(f"- `{item}`" for item in actions) if actions else "- No actions executed."
    heading = "Completed local action execution." if result.get("declared_completion") else "Blocked local action execution."
    return f"""{heading}

## Actions Executed

{actions_text}

## Files Changed

{files_text}
"""


def blocked_result(package: dict[str, Any], validation: dict[str, Any]) -> dict[str, Any]:
    return {
        "round_id": package.get("round_id", ""),
        "task_id": package.get("task_id", ""),
        "status": "blocked",
        "execution_mode": package.get("execution_mode", "local_action"),
        "declared_completion": False,
        "actions_executed": [],
        "files_changed": [],
        "commands_run": [],
        "tests_run": [],
        "known_risks": ["action validation failed"],
        "validation": validation,
        "completed_at": now(),
    }


def execute_local_action_package(
    package_path: str | Path,
    execution_root: str | Path = DEFAULT_EXECUTION_ROOT,
    observer_dir: str | Path = DEFAULT_OBSERVER_DIR,
    allowed_roots: tuple[Path, ...] = DEFAULT_ALLOWED_ROOTS,
) -> dict[str, Any]:
    package = load_action_package(package_path)
    validation = validate_action_package(package, allowed_roots=allowed_roots)

    if not validation["passed"]:
        result = blocked_result(package, validation)
        write_execution_artifacts(result, execution_root=execution_root, observer_dir=observer_dir)
        return {**result, "returncode": 2, "stdout": "", "stderr": "action validation failed"}

    files_changed: list[str] = []
    actions_executed: list[str] = []
    known_risks: list[str] = []

    try:
        for action in package["actions"]:
            changed_file = execute_action(action)
            files_changed.append(changed_file)
            actions_executed.append(str(action["action_id"]))
    except Exception as exc:
        known_risks.append(str(exc))

    success = not known_risks
    result = {
        "round_id": package["round_id"],
        "task_id": package["task_id"],
        "status": "success" if success else "failed",
        "execution_mode": "local_action",
        "declared_completion": success,
        "actions_executed": actions_executed,
        "files_changed": files_changed,
        "commands_run": [],
        "tests_run": [],
        "known_risks": known_risks,
        "validation": validation,
        "completed_at": now(),
    }
    write_execution_artifacts(result, execution_root=execution_root, observer_dir=observer_dir)
    return {
        **result,
        "returncode": 0 if success else 1,
        "stdout": f"executed {len(actions_executed)} actions" if success else "",
        "stderr": "" if success else "; ".join(known_risks),
    }


def write_execution_artifacts(
    result: dict[str, Any],
    execution_root: str | Path = DEFAULT_EXECUTION_ROOT,
    observer_dir: str | Path = DEFAULT_OBSERVER_DIR,
) -> None:
    task_id = str(result.get("task_id") or "UNKNOWN_TASK")
    task_dir = resolve_workspace_path(execution_root) / task_id
    write_json(task_dir / "execution_engine_result.json", result)
    write_text(task_dir / "API_RESPONSE.md", build_api_response(result))
    write_json(task_dir / "ACTION_APPLY_RESULT.json", {"files_changed": result.get("files_changed", [])})
    write_json(task_dir / "raw_api_response.json", {"source": "local_action_executor", **result})
    write_json(
        resolve_workspace_path(observer_dir) / "LATEST_FILE_CHANGES.json",
        {
            "round_id": result.get("round_id", ""),
            "files_changed": result.get("files_changed", []),
            "forbidden_changes": [],
            "forbidden_scope_touched": False,
            "observed_at": now(),
        },
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Execute a validated Workbench local action package.")
    parser.add_argument("--package", required=True, help="Path to action package JSON.")
    parser.add_argument("--execution-root", default=str(DEFAULT_EXECUTION_ROOT))
    parser.add_argument("--observer-dir", default=str(DEFAULT_OBSERVER_DIR))
    args = parser.parse_args()

    result = execute_local_action_package(
        package_path=args.package,
        execution_root=args.execution_root,
        observer_dir=args.observer_dir,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(int(result["returncode"]))


if __name__ == "__main__":
    main()
