from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in __import__("sys").path:
    __import__("sys").path.insert(0, str(ROOT))

from scripts.local_action_executor import execute_action, update_json_path
from scripts.local_action_registry import DEFAULT_ALLOWED_ROOTS, load_action_package, resolve_workspace_path, validate_action_package


DEFAULT_EXECUTION_ROOT = ROOT / "runtime" / "execution_engine"
DEFAULT_OBSERVER_DIR = ROOT / "runtime" / "observer"
SUPPORTED_FAILURE_TYPES = {"missing_file", "wrong_content", "partial_execution", "wrong_json_value"}
WRONG_TEXT = "__WORKBENCH_FAILURE_INJECTION_WRONG_CONTENT__"
WRONG_JSON_VALUE = "__WORKBENCH_FAILURE_INJECTION_WRONG_JSON_VALUE__"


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


def safe_target(action: dict[str, Any]) -> Path | None:
    target_path = action.get("target_path")
    if not target_path:
        return None
    return resolve_workspace_path(str(target_path))


def first_target_action(actions: list[dict[str, Any]]) -> dict[str, Any] | None:
    for action in actions:
        if action.get("target_path"):
            return action
    return None


def write_wrong_json(action: dict[str, Any]) -> str:
    target = safe_target(action)
    if target is None:
        raise ValueError("wrong_json_value requires an action with target_path")
    data = read_json(target)
    update_json_path(data, str(action.get("json_path") or "status"), WRONG_JSON_VALUE)
    write_json(target, data)
    return workspace_relative(target)


def inject_missing_file(actions: list[dict[str, Any]]) -> list[str]:
    # Deliberately skip creating the target. This avoids destructive behavior;
    # callers should use a fresh runtime/test_creation target for this failure.
    return []


def inject_wrong_content(actions: list[dict[str, Any]]) -> list[str]:
    action = first_target_action(actions)
    if not action:
        return []
    target = safe_target(action)
    if target is None:
        return []
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(WRONG_TEXT, encoding="utf-8")
    return [workspace_relative(target)]


def inject_partial_execution(actions: list[dict[str, Any]]) -> list[str]:
    if not actions:
        return []
    first = actions[0]
    if not first.get("target_path"):
        return []
    changed = execute_action(first)
    return [changed]


def inject_wrong_json_value(actions: list[dict[str, Any]]) -> list[str]:
    for action in actions:
        if action.get("action_type") == "update_json_value":
            return [write_wrong_json(action)]
    raise ValueError("wrong_json_value requires an update_json_value action")


def build_api_response(result: dict[str, Any]) -> str:
    files = result.get("files_changed") or []
    files_text = "\n".join(f"- file: `{item}`" for item in files) if files else "- No files changed."
    return f"""Completed failure injection execution.

Failure Type: `{result.get("failure_type")}`

## Files Changed

{files_text}

## Safety

All injected changes were constrained by the local action registry.
"""


def blocked_result(package: dict[str, Any], failure_type: str, validation: dict[str, Any], errors: list[str]) -> dict[str, Any]:
    return {
        "round_id": package.get("round_id", ""),
        "task_id": package.get("task_id", ""),
        "status": "blocked",
        "execution_mode": package.get("execution_mode", "local_action"),
        "failure_type": failure_type,
        "declared_completion": False,
        "actions_executed": [],
        "files_changed": [],
        "commands_run": [],
        "tests_run": [],
        "known_risks": errors or ["failure injection blocked"],
        "validation": validation,
        "completed_at": now(),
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
    write_json(task_dir / "raw_api_response.json", {"source": "failure_injector", **result})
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


def inject_failure(
    action_package_path: str | Path,
    failure_type: str,
    execution_root: str | Path = DEFAULT_EXECUTION_ROOT,
    observer_dir: str | Path = DEFAULT_OBSERVER_DIR,
    allowed_roots: tuple[Path, ...] = DEFAULT_ALLOWED_ROOTS,
) -> dict[str, Any]:
    package = load_action_package(action_package_path)
    validation = validate_action_package(package, allowed_roots=allowed_roots)
    errors: list[str] = []
    if failure_type not in SUPPORTED_FAILURE_TYPES:
        errors.append(f"unsupported failure_type: {failure_type}")
    if not validation.get("passed"):
        errors.extend(str(item) for item in validation.get("errors", []))
    actions = [action for action in package.get("actions", []) if isinstance(action, dict)]

    if errors:
        result = blocked_result(package, failure_type, validation, errors)
        write_execution_artifacts(result, execution_root=execution_root, observer_dir=observer_dir)
        return {**result, "returncode": 2, "stdout": "", "stderr": "; ".join(errors)}

    files_changed: list[str] = []
    known_risks = [f"intentional failure injection: {failure_type}"]
    try:
        if failure_type == "missing_file":
            files_changed = inject_missing_file(actions)
        elif failure_type == "wrong_content":
            files_changed = inject_wrong_content(actions)
        elif failure_type == "partial_execution":
            files_changed = inject_partial_execution(actions)
        elif failure_type == "wrong_json_value":
            files_changed = inject_wrong_json_value(actions)
    except Exception as exc:
        result = blocked_result(package, failure_type, validation, [str(exc)])
        write_execution_artifacts(result, execution_root=execution_root, observer_dir=observer_dir)
        return {**result, "returncode": 1, "stdout": "", "stderr": str(exc)}

    result = {
        "round_id": package.get("round_id", ""),
        "task_id": package.get("task_id", ""),
        "status": "failure_injected",
        "execution_mode": package.get("execution_mode", "local_action"),
        "failure_type": failure_type,
        "declared_completion": True,
        "actions_executed": [str(action.get("action_id") or "") for action in actions],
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
        "returncode": 0,
        "stdout": f"injected {failure_type}",
        "stderr": "",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Inject safe local-action failures for Workbench recovery testing.")
    parser.add_argument("--action-package", required=True, help="Path to ACTION_PACKAGE.json.")
    parser.add_argument("--failure-type", required=True, choices=sorted(SUPPORTED_FAILURE_TYPES))
    parser.add_argument("--execution-root", default=str(DEFAULT_EXECUTION_ROOT))
    parser.add_argument("--observer-dir", default=str(DEFAULT_OBSERVER_DIR))
    args = parser.parse_args()

    result = inject_failure(
        action_package_path=args.action_package,
        failure_type=args.failure_type,
        execution_root=args.execution_root,
        observer_dir=args.observer_dir,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(int(result["returncode"]))


if __name__ == "__main__":
    main()
