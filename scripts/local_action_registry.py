from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SCHEMA_PATH = ROOT / "runtime" / "action_registry" / "local_action_schema.json"
DEFAULT_ALLOWED_ROOTS = (ROOT / "runtime" / "test_creation",)
EXTRA_FORBIDDEN_ACTION_TYPES = {"network_request", "database_write"}


def load_json(path: str | Path) -> dict[str, Any]:
    target = resolve_workspace_path(path)
    return json.loads(target.read_text(encoding="utf-8"))


def load_action_package(path: str | Path) -> dict[str, Any]:
    data = load_json(path)
    return data if isinstance(data, dict) else {"_invalid_package": "Action package must be a JSON object."}


def load_schema(path: str | Path = DEFAULT_SCHEMA_PATH) -> dict[str, Any]:
    return load_json(path)


def resolve_workspace_path(path: str | Path) -> Path:
    value = Path(path)
    return value if value.is_absolute() else ROOT / value


def is_relative_to(path: Path, parent: Path) -> bool:
    try:
        path.resolve().relative_to(parent.resolve())
    except ValueError:
        return False
    return True


def has_parent_traversal(path_text: str | Path) -> bool:
    return ".." in Path(path_text).parts


def validate_safe_path(
    path_text: Any,
    field_name: str,
    allowed_roots: tuple[Path, ...] = DEFAULT_ALLOWED_ROOTS,
) -> list[str]:
    errors: list[str] = []
    if not isinstance(path_text, str) or not path_text.strip():
        return [f"{field_name} must be a non-empty string"]
    if has_parent_traversal(path_text):
        errors.append(f"{field_name} may not contain parent traversal: {path_text}")
        return errors

    target = resolve_workspace_path(path_text)
    if not any(is_relative_to(target, root) for root in allowed_roots):
        allowed = ", ".join(str(root.relative_to(ROOT)) for root in allowed_roots)
        errors.append(f"{field_name} is outside allowed scope ({allowed}): {path_text}")
    return errors


def validate_action_package(
    package: dict[str, Any],
    schema: dict[str, Any] | None = None,
    allowed_roots: tuple[Path, ...] = DEFAULT_ALLOWED_ROOTS,
) -> dict[str, Any]:
    schema = schema or load_schema()
    errors: list[str] = []

    if package.get("_invalid_package"):
        errors.append(str(package["_invalid_package"]))

    required_package_fields = schema.get("package_required_fields") or []
    for field in required_package_fields:
        if field not in package:
            errors.append(f"missing required package field: {field}")

    if package.get("execution_mode") != schema.get("execution_mode"):
        errors.append(f"execution_mode must be {schema.get('execution_mode')}")

    actions = package.get("actions")
    if not isinstance(actions, list) or not actions:
        errors.append("actions must be a non-empty list")
        actions = []

    allowed_action_types = set(schema.get("allowed_action_types") or [])
    forbidden_action_types = set(schema.get("forbidden_action_types") or []) | EXTRA_FORBIDDEN_ACTION_TYPES
    action_specs = schema.get("actions") or {}

    for index, action in enumerate(actions):
        label = f"actions[{index}]"
        if not isinstance(action, dict):
            errors.append(f"{label} must be an object")
            continue

        action_type = str(action.get("action_type") or "")
        if action_type in forbidden_action_types or action_type not in allowed_action_types:
            errors.append(f"action_type {action_type or '<missing>'} is not allowed")
            continue

        required_fields = action_specs.get(action_type, {}).get("required_fields") or []
        for field in required_fields:
            if field not in action:
                errors.append(f"{label} missing required field: {field}")

        if "target_path" in action:
            errors.extend(validate_safe_path(action.get("target_path"), f"{label}.target_path", allowed_roots))
        if "source_path" in action:
            errors.extend(validate_safe_path(action.get("source_path"), f"{label}.source_path", allowed_roots))

    return {
        "passed": not errors,
        "errors": errors,
        "actions_count": len(actions),
    }


def validate_action_package_file(
    package_path: str | Path,
    schema_path: str | Path = DEFAULT_SCHEMA_PATH,
    allowed_roots: tuple[Path, ...] = DEFAULT_ALLOWED_ROOTS,
) -> dict[str, Any]:
    package = load_action_package(package_path)
    schema = load_schema(schema_path)
    return validate_action_package(package, schema=schema, allowed_roots=allowed_roots)


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate a Workbench local action package.")
    parser.add_argument("--package", required=True, help="Path to action package JSON.")
    parser.add_argument("--schema", default=str(DEFAULT_SCHEMA_PATH), help="Path to local action schema JSON.")
    args = parser.parse_args()

    result = validate_action_package_file(args.package, schema_path=args.schema)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
