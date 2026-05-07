from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in __import__("sys").path:
    __import__("sys").path.insert(0, str(ROOT))

from scripts.local_action_registry import load_action_package, validate_action_package


DEFAULT_ROUND_ID = "ROUND-TEST-005"
DEFAULT_MARKER_PATH = ROOT / "runtime" / "test_creation" / "round_test_005_marker.txt"
DEFAULT_RESULTS_ROOT = ROOT / "runtime" / "results"
DEFAULT_VERIFICATION_DIR = ROOT / "runtime" / "verification"
DEFAULT_QUEUE_ROOT = ROOT / "workbench_execution_queue"
DEFAULT_VERIFICATION_SCHEMA_PATH = ROOT / "runtime" / "verification" / "verification_schema.json"
MARKER_TOKEN = "ROUND-SYS-005"


def resolve_workspace_path(path: str | Path) -> Path:
    value = Path(path)
    return value if value.is_absolute() else ROOT / value


def read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {"_read_error": f"Invalid JSON: {path}"}
    return data if isinstance(data, dict) else {"value": data}


def load_verification_schema(path: str | Path = DEFAULT_VERIFICATION_SCHEMA_PATH) -> dict[str, Any]:
    return read_json(resolve_workspace_path(path))


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def normalize_path(path: str | Path) -> str:
    return str(path).replace("/", "\\")


def workspace_relative(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def path_matches(path_a: str | Path, path_b: str | Path) -> bool:
    return normalize_path(path_a).lower() == normalize_path(path_b).lower()


def path_in_changed_files(path: Path, files_changed: list[Any]) -> bool:
    relative = workspace_relative(path)
    return any(path_matches(item, relative) or path_matches(item, path) for item in files_changed)


def get_json_path_value(data: dict[str, Any], json_path: str) -> tuple[bool, Any]:
    current: Any = data
    for part in [item for item in json_path.split(".") if item]:
        if not isinstance(current, dict) or part not in current:
            return False, None
        current = current[part]
    return True, current


def build_markdown(result: dict[str, Any]) -> str:
    checks = result.get("checks") or {}
    check_lines = "\n".join(f"- {name}: `{value}`" for name, value in checks.items())
    reasons = result.get("reasons") or []
    reason_lines = "\n".join(f"- {reason}" for reason in reasons) if reasons else "- No failure reasons."
    return f"""# Verification Result

Round: `{result.get("round_id")}`

Status: `{result.get("status")}`

Passed: `{result.get("passed")}`

## Checks

{check_lines}

## Reasons

{reason_lines}
"""


def generate_verification(
    round_id: str = DEFAULT_ROUND_ID,
    marker_path: str | Path = DEFAULT_MARKER_PATH,
    results_root: str | Path = DEFAULT_RESULTS_ROOT,
    verification_dir: str | Path = DEFAULT_VERIFICATION_DIR,
) -> dict[str, Any]:
    marker = resolve_workspace_path(marker_path)
    results_root = resolve_workspace_path(results_root)
    verification_dir = resolve_workspace_path(verification_dir)
    result_path = results_root / round_id / "RESULT.json"

    marker_text = marker.read_text(encoding="utf-8", errors="replace") if marker.exists() else ""
    result_package = read_json(result_path)
    marker_relative = workspace_relative(marker)
    files_changed = [normalize_path(item) for item in result_package.get("files_changed", [])]

    checks = {
        "marker_exists": marker.exists(),
        "marker_content_ok": MARKER_TOKEN in marker_text,
        "result_exists": result_path.exists(),
        "result_declared_completion": bool(result_package.get("declared_completion")),
        "result_files_changed_ok": normalize_path(marker_relative) in files_changed,
    }

    reasons: list[str] = []
    if not checks["marker_exists"]:
        reasons.append("Marker file is missing.")
    if checks["marker_exists"] and not checks["marker_content_ok"]:
        reasons.append(f"Marker file content does not contain {MARKER_TOKEN}.")
    if not checks["result_exists"]:
        reasons.append("RESULT.json is missing.")
    if checks["result_exists"] and not checks["result_declared_completion"]:
        reasons.append("RESULT.json declared_completion is not true.")
    if checks["result_exists"] and not checks["result_files_changed_ok"]:
        reasons.append("RESULT.json files_changed does not include marker file.")

    passed = all(checks.values())
    result = {
        "round_id": round_id,
        "status": "passed" if passed else "failed",
        "passed": passed,
        "checks": checks,
    }
    if reasons:
        result["reasons"] = reasons

    write_json(verification_dir / "VERIFICATION_RESULT.json", result)
    write_text(verification_dir / "VERIFICATION_RESULT.md", build_markdown(result))
    return result


def expected_text_after_ordered_actions(action: dict[str, Any], actions: list[dict[str, Any]]) -> str:
    target = str(action.get("target_path") or "")
    expected = ""
    seen_anchor = False
    for item in actions:
        if str(item.get("target_path") or "") != target:
            continue
        item_type = item.get("action_type")
        if item is action:
            seen_anchor = True
        if item_type == "write_file":
            expected = str(item.get("content", ""))
        elif item_type == "append_file":
            expected += str(item.get("content", ""))
        if item is action:
            continue
    return expected if seen_anchor else str(action.get("content", ""))


def verify_action(action: dict[str, Any], schema: dict[str, Any], files_changed: list[Any], actions: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    action_id = str(action.get("action_id") or "")
    action_type = str(action.get("action_type") or "")
    strategies = schema.get("strategies") or {}
    if action_type not in strategies:
        return {
            "action_id": action_id,
            "action_type": action_type,
            "passed": False,
            "checks": {"strategy_supported": False},
            "reasons": [schema.get("unsupported_action_behavior", {}).get("reason") or f"Unsupported action_type: {action_type}"],
        }

    checks: dict[str, bool] = {"strategy_supported": True}
    reasons: list[str] = []
    target_path = resolve_workspace_path(str(action.get("target_path") or "")) if action.get("target_path") else ROOT / "__missing_target__"

    if action_type == "write_file":
        target_text = target_path.read_text(encoding="utf-8", errors="replace") if target_path.exists() else ""
        expected_text = expected_text_after_ordered_actions(action, actions or [action])
        checks["target_file_exists"] = target_path.exists()
        checks["target_content_equals_action_content"] = target_text == expected_text
        checks["files_changed_ok"] = path_in_changed_files(target_path, files_changed)
        if not checks["target_file_exists"]:
            reasons.append(f"{action_id}: target file is missing.")
        if checks["target_file_exists"] and not checks["target_content_equals_action_content"]:
            reasons.append(f"{action_id}: target content does not match expected ordered text content.")

    elif action_type == "append_file":
        target_text = target_path.read_text(encoding="utf-8", errors="replace") if target_path.exists() else ""
        checks["target_file_exists"] = target_path.exists()
        checks["target_content_contains_appended_content"] = str(action.get("content", "")) in target_text
        checks["files_changed_ok"] = path_in_changed_files(target_path, files_changed)
        if not checks["target_file_exists"]:
            reasons.append(f"{action_id}: target file is missing.")
        if checks["target_file_exists"] and not checks["target_content_contains_appended_content"]:
            reasons.append(f"{action_id}: target content does not contain action.content.")

    elif action_type == "copy_file":
        source_path = resolve_workspace_path(str(action.get("source_path") or "")) if action.get("source_path") else ROOT / "__missing_source__"
        source_text = source_path.read_text(encoding="utf-8", errors="replace") if source_path.exists() else ""
        target_text = target_path.read_text(encoding="utf-8", errors="replace") if target_path.exists() else ""
        checks["source_file_exists"] = source_path.exists()
        checks["target_file_exists"] = target_path.exists()
        checks["target_content_equals_source_content"] = source_path.exists() and target_path.exists() and target_text == source_text
        checks["files_changed_ok"] = path_in_changed_files(target_path, files_changed)
        if not checks["source_file_exists"]:
            reasons.append(f"{action_id}: source file is missing.")
        if not checks["target_file_exists"]:
            reasons.append(f"{action_id}: target file is missing.")
        if checks["source_file_exists"] and checks["target_file_exists"] and not checks["target_content_equals_source_content"]:
            reasons.append(f"{action_id}: target content does not equal source content.")

    elif action_type == "update_json_value":
        checks["target_file_exists"] = target_path.exists()
        data = read_json(target_path)
        checks["target_json_is_valid"] = target_path.exists() and "_read_error" not in data
        found, value = get_json_path_value(data, str(action.get("json_path") or ""))
        checks["json_path_exists"] = found
        checks["json_path_value_equals_action_value"] = found and value == action.get("value")
        checks["files_changed_ok"] = path_in_changed_files(target_path, files_changed)
        if not checks["target_file_exists"]:
            reasons.append(f"{action_id}: target file is missing.")
        if checks["target_file_exists"] and not checks["target_json_is_valid"]:
            reasons.append(f"{action_id}: target JSON is invalid.")
        if checks["target_json_is_valid"] and not checks["json_path_exists"]:
            reasons.append(f"{action_id}: JSON key path is missing.")
        if checks["json_path_exists"] and not checks["json_path_value_equals_action_value"]:
            reasons.append(f"{action_id}: JSON key path value does not equal action.value.")

    if not checks.get("files_changed_ok", False):
        reasons.append(f"{action_id}: RESULT.json files_changed does not include action target_path.")

    return {
        "action_id": action_id,
        "action_type": action_type,
        "target_path": workspace_relative(target_path) if action.get("target_path") else "",
        "passed": all(checks.values()),
        "checks": checks,
        "reasons": reasons,
    }


def generate_local_action_verification(
    round_id: str = "ROUND-TEST-006",
    action_package_path: str | Path | None = None,
    results_root: str | Path = DEFAULT_RESULTS_ROOT,
    verification_dir: str | Path = DEFAULT_VERIFICATION_DIR,
) -> dict[str, Any]:
    action_package_path = action_package_path or DEFAULT_QUEUE_ROOT / round_id / "ACTION_PACKAGE.json"
    package_path = resolve_workspace_path(action_package_path)
    results_root = resolve_workspace_path(results_root)
    verification_dir = resolve_workspace_path(verification_dir)
    result_path = results_root / round_id / "RESULT.json"

    action_package = load_action_package(package_path) if package_path.exists() else {}
    registry_result = validate_action_package(action_package) if package_path.exists() else {
        "passed": False,
        "errors": ["ACTION_PACKAGE.json is missing."],
        "actions_count": 0,
    }
    result_package = read_json(result_path)
    files_changed = result_package.get("files_changed", [])
    verification_schema = load_verification_schema()
    actions = [action for action in action_package.get("actions", []) if isinstance(action, dict)]
    action_results = [verify_action(action, verification_schema, files_changed, actions=actions) for action in actions]

    checks = {
        "action_package_exists": package_path.exists(),
        "registry_validation_passed": bool(registry_result.get("passed")),
        "result_exists": result_path.exists(),
        "result_declared_completion": bool(result_package.get("declared_completion")),
        "verification_schema_loaded": bool(verification_schema.get("strategies")),
        "actions_present": bool(actions),
        "actions_passed": bool(action_results) and all(item.get("passed") for item in action_results),
    }

    reasons: list[str] = []
    if not checks["action_package_exists"]:
        reasons.append("ACTION_PACKAGE.json is missing.")
    if checks["action_package_exists"] and not checks["registry_validation_passed"]:
        reasons.append("Registry validation failed.")
    if not checks["result_exists"]:
        reasons.append("RESULT.json is missing.")
    if checks["result_exists"] and not checks["result_declared_completion"]:
        reasons.append("RESULT.json declared_completion is not true.")
    if not checks["verification_schema_loaded"]:
        reasons.append("Verification schema is missing or empty.")
    if checks["action_package_exists"] and not checks["actions_present"]:
        reasons.append("ACTION_PACKAGE.json has no valid actions.")
    for action_result in action_results:
        reasons.extend(action_result.get("reasons", []))

    passed = all(checks.values())
    result = {
        "round_id": round_id,
        "status": "passed" if passed else "failed",
        "passed": passed,
        "checks": checks,
        "action_checks": action_results,
        "registry_validation": registry_result,
        "action_package_path": str(package_path),
    }
    if reasons:
        result["reasons"] = reasons

    write_json(verification_dir / "VERIFICATION_RESULT.json", result)
    write_text(verification_dir / "VERIFICATION_RESULT.md", build_markdown(result))
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate local verification result from marker and result package.")
    parser.add_argument("--round-id", default=DEFAULT_ROUND_ID)
    parser.add_argument("--marker-path", default=str(DEFAULT_MARKER_PATH))
    parser.add_argument("--execution-mode", choices=["local_safe", "local_action"], default="local_safe")
    parser.add_argument("--action-package")
    parser.add_argument("--results-root", default=str(DEFAULT_RESULTS_ROOT))
    parser.add_argument("--verification-dir", default=str(DEFAULT_VERIFICATION_DIR))
    args = parser.parse_args()

    if args.execution_mode == "local_action":
        result = generate_local_action_verification(
            round_id=args.round_id,
            action_package_path=args.action_package,
            results_root=args.results_root,
            verification_dir=args.verification_dir,
        )
    else:
        result = generate_verification(
            round_id=args.round_id,
            marker_path=args.marker_path,
            results_root=args.results_root,
            verification_dir=args.verification_dir,
        )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
