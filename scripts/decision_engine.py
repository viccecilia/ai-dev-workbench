from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_VERIFICATION_PATH = ROOT / "runtime" / "verification" / "VERIFICATION_RESULT.json"
DEFAULT_ROUND_SUMMARY_PATH = ROOT / "runtime" / "results" / "ROUND_SUMMARY.md"
DEFAULT_OUTPUT_PATH = ROOT / "runtime" / "project_state" / "DECISION_RESULT.json"


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def resolve_workspace_path(path: str | Path) -> Path:
    value = Path(path)
    return value if value.is_absolute() else ROOT / value


def read_json(path: str | Path) -> dict[str, Any]:
    target = resolve_workspace_path(path)
    if not target.exists():
        return {}
    try:
        data = json.loads(target.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError:
        return {}
    return data if isinstance(data, dict) else {"value": data}


def read_text(path: str | Path | None) -> str:
    if path is None:
        return ""
    target = resolve_workspace_path(path)
    if not target.exists():
        return ""
    return target.read_text(encoding="utf-8", errors="replace")


def write_json(path: str | Path, data: dict[str, Any]) -> None:
    target = resolve_workspace_path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def flatten_reasons(verification: dict[str, Any], round_summary: str = "") -> list[str]:
    reasons = [str(item) for item in verification.get("reasons") or []]
    for action_check in verification.get("action_checks") or []:
        if isinstance(action_check, dict):
            reasons.extend(str(item) for item in action_check.get("reasons") or [])
    if round_summary:
        reasons.append(round_summary)
    return reasons


def classify_failure(verification: dict[str, Any], round_summary: str = "") -> tuple[str, str]:
    reasons = flatten_reasons(verification, round_summary)
    reason_text = " ".join(reasons).lower()
    action_checks = [item for item in verification.get("action_checks") or [] if isinstance(item, dict)]

    if any(token in reason_text for token in ["json key path value", "json key path is missing", "target json is invalid"]):
        return "json_mismatch", "JSON value does not match expected action value"

    if len(action_checks) > 1:
        passed_count = sum(1 for item in action_checks if item.get("passed"))
        failed_count = sum(1 for item in action_checks if not item.get("passed"))
        if passed_count and failed_count:
            return "partial_execution", "only part of the declared actions passed verification"

    if any(token in reason_text for token in ["target file is missing", "marker file is missing", "missing target"]):
        return "missing_output", "expected output file is missing"

    if any(
        token in reason_text
        for token in [
            "content does not match",
            "content does not contain",
            "content does not equal",
            "does not equal source content",
        ]
    ):
        return "content_mismatch", "target content does not match expected"

    if "files_changed does not include" in reason_text and len(action_checks) > 1:
        return "partial_execution", "some declared action outputs were not reported as changed"

    return "unknown_failure", "verification failed but no known failure classifier matched"


def decide_from_verification(
    verification_path: str | Path = DEFAULT_VERIFICATION_PATH,
    round_summary_path: str | Path | None = None,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
) -> dict[str, Any]:
    verification = read_json(verification_path)
    round_summary = read_text(round_summary_path)
    passed = bool(verification.get("passed"))

    if passed:
        result = {
            "decision": "continue",
            "failure_type": "",
            "reason": "verification passed",
            "round_id": verification.get("round_id", ""),
            "verification_status": verification.get("status", "passed"),
            "generated_at": now(),
            "source_paths": {
                "verification": str(resolve_workspace_path(verification_path)),
                "round_summary": str(resolve_workspace_path(round_summary_path)) if round_summary_path else "",
            },
        }
        write_json(output_path, result)
        return result

    failure_type, reason = classify_failure(verification, round_summary)
    result = {
        "decision": "retry_with_fix",
        "failure_type": failure_type,
        "reason": reason,
        "round_id": verification.get("round_id", ""),
        "verification_status": verification.get("status", "failed"),
        "generated_at": now(),
        "source_paths": {
            "verification": str(resolve_workspace_path(verification_path)),
            "round_summary": str(resolve_workspace_path(round_summary_path)) if round_summary_path else "",
        },
    }
    write_json(output_path, result)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Classify verification failures into actionable Workbench decisions.")
    parser.add_argument("--verification-path", default=str(DEFAULT_VERIFICATION_PATH))
    parser.add_argument("--round-summary-path", default=None)
    parser.add_argument("--output-path", default=str(DEFAULT_OUTPUT_PATH))
    args = parser.parse_args()

    result = decide_from_verification(
        verification_path=args.verification_path,
        round_summary_path=args.round_summary_path,
        output_path=args.output_path,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0)


if __name__ == "__main__":
    main()
