from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_GOAL_PATH = ROOT / "runtime" / "goal_state" / "NEXT_GOAL.md"
DEFAULT_OUTPUT_PATH = ROOT / "runtime" / "goal_state" / "PARSED_GOAL.json"

FIELD_MAP = {
    "Goal ID": "goal_id",
    "Goal Name": "goal_name",
    "Goal Type": "goal_type",
    "Target Scope": "target_scope",
    "Allowed Actions": "allowed_actions",
    "Forbidden Scope": "forbidden_scope",
    "Expected Output": "expected_output",
    "Acceptance Criteria": "acceptance_criteria",
}
OPTIONAL_FIELD_MAP = {
    "Action Hint": "action_hint",
    "Expected Action Type": "expected_action_type",
    "Reason": "reason",
    "Failure Type": "failure_type",
    "Source": "source",
    "Raw User Task": "raw_user_task",
    "Original Prompt": "original_prompt",
}
LIST_FIELDS = {"allowed_actions", "forbidden_scope", "expected_output", "acceptance_criteria"}
MULTILINE_FIELDS = {"raw_user_task", "original_prompt"}


def resolve_workspace_path(path: str | Path) -> Path:
    value = Path(path)
    return value if value.is_absolute() else ROOT / value


def write_json(path: str | Path, data: dict[str, Any]) -> None:
    target = resolve_workspace_path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def parse_goal_text(text: str) -> dict[str, Any]:
    parsed: dict[str, Any] = {}
    current_key = ""
    in_fenced_block = False

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if current_key in MULTILINE_FIELDS:
            if line.startswith("```"):
                in_fenced_block = not in_fenced_block
                continue
            if in_fenced_block:
                existing = str(parsed.get(current_key) or "")
                parsed[current_key] = f"{existing}\n{raw_line}".strip("\n")
                continue

        if not line:
            continue

        matched_field = ""
        for label, key in {**FIELD_MAP, **OPTIONAL_FIELD_MAP}.items():
            prefix = f"{label}:"
            if line.startswith(prefix):
                matched_field = key
                value = line[len(prefix) :].strip()
                if key in LIST_FIELDS:
                    parsed[key] = [value] if value else []
                elif key in MULTILINE_FIELDS:
                    parsed[key] = value
                else:
                    parsed[key] = value
                current_key = key
                break

        if matched_field:
            continue

        if line.startswith("- ") and current_key in LIST_FIELDS:
            parsed.setdefault(current_key, []).append(line[2:].strip())
        elif current_key in MULTILINE_FIELDS:
            existing = str(parsed.get(current_key) or "")
            parsed[current_key] = f"{existing}\n{raw_line}".strip("\n")

    errors = validate_parsed_goal(parsed)
    result = {
        "passed": not errors,
        "errors": errors,
        **parsed,
    }
    return result


def validate_parsed_goal(parsed: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    for label, key in FIELD_MAP.items():
        value = parsed.get(key)
        if key in LIST_FIELDS:
            if not isinstance(value, list) or not value:
                errors.append(f"missing required field: {label}")
        elif not isinstance(value, str) or not value.strip():
            errors.append(f"missing required field: {label}")
    return errors


def parse_goal_file(
    goal_path: str | Path = DEFAULT_GOAL_PATH,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
) -> dict[str, Any]:
    source = resolve_workspace_path(goal_path)
    if not source.exists():
        result = {
            "passed": False,
            "errors": [f"goal file not found: {source}"],
        }
        write_json(output_path, result)
        return result

    result = parse_goal_text(source.read_text(encoding="utf-8", errors="replace"))
    write_json(output_path, result)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Parse NEXT_GOAL.md into PARSED_GOAL.json.")
    parser.add_argument("--goal-path", default=str(DEFAULT_GOAL_PATH))
    parser.add_argument("--output-path", default=str(DEFAULT_OUTPUT_PATH))
    args = parser.parse_args()

    result = parse_goal_file(goal_path=args.goal_path, output_path=args.output_path)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
