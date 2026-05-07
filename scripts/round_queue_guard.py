from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

DEFAULT_ITERATION_DIR = ROOT / "runtime" / "iteration_loop"
DEFAULT_RESULTS_ROOT = ROOT / "runtime" / "results"
DEFAULT_VERIFICATION_DIR = ROOT / "runtime" / "verification"
DEFAULT_OBSERVER_DIR = ROOT / "runtime" / "observer"


def _resolve_path(path: str | Path) -> Path:
    value = Path(path)
    return value if value.is_absolute() else ROOT / value


def _read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {"_read_error": f"Invalid JSON: {path}"}
    return data if isinstance(data, dict) else {"value": data}


def _write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _round_id_from_current(iteration_dir: Path, explicit_round_id: str | None = None) -> str:
    if explicit_round_id:
        return explicit_round_id
    current = _read_json(iteration_dir / "CURRENT_ROUND.json")
    return str(current.get("round_id") or current.get("id") or "")


def _truthy(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in {"true", "yes", "1", "passed", "success"}
    return bool(value)


def _status_is_passed(status: Any) -> bool:
    return str(status or "").strip().lower() in {"passed", "pass", "success", "accepted", "completed"}


def _status_is_failed(status: Any) -> bool:
    return str(status or "").strip().lower() in {"failed", "fail", "error", "blocked"}


def _extract_forbidden_changes(changes: dict[str, Any]) -> list[Any]:
    candidates = [
        changes.get("forbidden_changes"),
        changes.get("forbidden_paths"),
        changes.get("touched_forbidden_paths"),
        changes.get("changed_paths_outside_allowed_scope"),
    ]

    found: list[Any] = []
    for candidate in candidates:
        if not candidate:
            continue
        if isinstance(candidate, list):
            found.extend(candidate)
        else:
            found.append(candidate)

    if _truthy(changes.get("forbidden_scope_touched")):
        found.append("forbidden_scope_touched")

    return found


def _scope_check_required(result: dict[str, Any], verification: dict[str, Any]) -> bool:
    if "verification_status" in verification:
        return True
    if str(result.get("execution_mode") or "").strip().lower() == "codex":
        return True
    source_artifacts = result.get("source_artifacts") if isinstance(result.get("source_artifacts"), dict) else {}
    return any("codex" in str(value).lower() for value in source_artifacts.values())


def _summary_quality_required(result: dict[str, Any], verification: dict[str, Any]) -> bool:
    if "summary_quality_passed" in verification:
        return True
    return _scope_check_required(result, verification)


def evaluate_gate(
    round_id: str | None = None,
    iteration_dir: str | Path = DEFAULT_ITERATION_DIR,
    results_root: str | Path = DEFAULT_RESULTS_ROOT,
    verification_dir: str | Path = DEFAULT_VERIFICATION_DIR,
    observer_dir: str | Path = DEFAULT_OBSERVER_DIR,
) -> dict[str, Any]:
    iteration_dir = _resolve_path(iteration_dir)
    results_root = _resolve_path(results_root)
    verification_dir = _resolve_path(verification_dir)
    observer_dir = _resolve_path(observer_dir)

    current_round_id = _round_id_from_current(iteration_dir, round_id)
    result_path = results_root / current_round_id / "RESULT.json"
    scoped_verification_path = results_root / current_round_id / "VERIFICATION_RESULT.json"
    verification_path = scoped_verification_path if scoped_verification_path.exists() else verification_dir / "VERIFICATION_RESULT.json"
    changes_path = observer_dir / "LATEST_FILE_CHANGES.json"

    result = _read_json(result_path)
    verification = _read_json(verification_path)
    changes = _read_json(changes_path)
    forbidden_changes = _extract_forbidden_changes(changes)

    checks = {
        "result_exists": result_path.exists(),
        "round_id_matches": True,
        "declared_completion": False,
        "verification_exists": verification_path.exists(),
        "verification_round_matches": True,
        "verification_passed": False,
        "scope_clean_present": False,
        "scope_clean": False,
        "summary_quality_present": False,
        "summary_quality_passed": False,
        "forbidden_changes_clean": not bool(forbidden_changes),
    }

    reasons: list[str] = []
    action = "start_next_ready_round"
    gate_status = "pass"

    if not checks["result_exists"]:
        action = "request_human_decision"
        gate_status = "needs_human"
        reasons.append("RESULT.json is missing.")
    else:
        result_round_id = str(result.get("round_id") or current_round_id)
        checks["round_id_matches"] = result_round_id == current_round_id
        checks["declared_completion"] = _truthy(result.get("declared_completion"))

        if not checks["round_id_matches"]:
            action = "request_human_decision"
            gate_status = "needs_human"
            reasons.append("RESULT.json round_id does not match CURRENT_ROUND.")

        if not checks["declared_completion"]:
            action = "request_human_decision"
            gate_status = "needs_human"
            reasons.append("Codex did not declare completion.")

    verification_status = verification.get("verification_status", verification.get("status"))
    if checks["verification_exists"]:
        verification_round_id = str(verification.get("round_id") or "").strip()
        checks["verification_round_matches"] = not verification_round_id or verification_round_id == current_round_id
        if not checks["verification_round_matches"]:
            action = "request_human_decision"
            gate_status = "needs_human"
            reasons.append("VERIFICATION_RESULT.json round_id does not match CURRENT_ROUND.")
    checks["verification_passed"] = checks["verification_exists"] and _status_is_passed(verification_status)
    verification_checks = verification.get("checks") if isinstance(verification.get("checks"), dict) else {}
    scope_required = checks["verification_exists"] and _scope_check_required(result, verification)
    summary_quality_required = checks["verification_exists"] and _summary_quality_required(result, verification)
    if checks["verification_exists"] and "scope_clean" in verification_checks:
        checks["scope_clean_present"] = True
        checks["scope_clean"] = _truthy(verification_checks.get("scope_clean"))
    elif checks["verification_exists"] and not scope_required:
        checks["scope_clean"] = True
    if checks["verification_exists"] and "summary_quality_passed" in verification:
        checks["summary_quality_present"] = True
        checks["summary_quality_passed"] = _truthy(verification.get("summary_quality_passed"))
    elif checks["verification_exists"] and "summary_quality_passed" in verification_checks:
        checks["summary_quality_present"] = True
        checks["summary_quality_passed"] = _truthy(verification_checks.get("summary_quality_passed"))
    elif checks["verification_exists"] and not summary_quality_required:
        checks["summary_quality_passed"] = True
    if not checks["verification_exists"]:
        action = "request_human_decision"
        gate_status = "needs_human"
        reasons.append("VERIFICATION_RESULT.json is missing.")
    elif not checks["verification_round_matches"]:
        action = "request_human_decision"
        gate_status = "needs_human"
    elif _status_is_failed(verification_status):
        action = "stop_due_to_failure"
        gate_status = "fail"
        reasons.append("Verification failed.")
    elif not checks["verification_passed"]:
        action = "request_human_decision"
        gate_status = "needs_human"
        reasons.append("Verification status is not passed.")

    if forbidden_changes:
        action = "stop_due_to_scope_drift"
        gate_status = "fail"
        reasons.append("Codex modified files outside allowed scope or touched forbidden scope")

    if scope_required and not checks["scope_clean_present"]:
        action = "request_human_decision"
        gate_status = "needs_human"
        reasons.append("VERIFICATION_RESULT.json checks.scope_clean is missing.")
    elif scope_required and checks["scope_clean_present"] and not checks["scope_clean"]:
        action = "stop_due_to_scope_drift"
        gate_status = "fail"
        reasons.append("Codex modified files outside allowed scope or touched forbidden scope")

    if gate_status == "pass" and summary_quality_required and not checks["summary_quality_present"]:
        action = "stop_due_to_summary_quality"
        gate_status = "fail"
        reasons.append("VERIFICATION_RESULT.json summary_quality_passed is missing.")
    elif gate_status == "pass" and summary_quality_required and checks["summary_quality_present"] and not checks["summary_quality_passed"]:
        action = "stop_due_to_summary_quality"
        gate_status = "fail"
        reasons.append("Codex summary quality check failed.")

    if not reasons and not checks["verification_passed"]:
        action = "request_human_decision"
        gate_status = "needs_human"
        reasons.append("Verification evidence is missing.")

    decision = {
        "round_id": current_round_id,
        "gate_status": gate_status,
        "next_allowed_action": action,
        "checks": checks,
        "reasons": reasons,
        "paths": {
            "result": str(result_path),
            "verification": str(verification_path),
            "file_changes": str(changes_path),
        },
        "forbidden_changes": forbidden_changes,
    }

    _write_json(verification_dir / "GATE_DECISION.json", decision)
    if current_round_id:
        _write_json(results_root / current_round_id / "GATE_DECISION.json", decision)
    _write_text(iteration_dir / "NEXT_ALLOWED_ACTION.md", build_next_allowed_action(decision))
    return decision


def build_next_allowed_action(decision: dict[str, Any]) -> str:
    reasons = decision.get("reasons") or []
    reason_text = "\n".join(f"- {reason}" for reason in reasons) if reasons else "- All gate checks passed."
    return f"""# Next Allowed Action

Round: `{decision.get("round_id", "")}`

Gate Status: `{decision.get("gate_status", "unknown")}`

Next Allowed Action: `{decision.get("next_allowed_action", "request_human_decision")}`

## Reasons

{reason_text}
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate Workbench round gate decision.")
    parser.add_argument("--round-id")
    parser.add_argument("--iteration-dir", default=str(DEFAULT_ITERATION_DIR))
    parser.add_argument("--results-root", default=str(DEFAULT_RESULTS_ROOT))
    parser.add_argument("--verification-dir", default=str(DEFAULT_VERIFICATION_DIR))
    parser.add_argument("--observer-dir", default=str(DEFAULT_OBSERVER_DIR))
    args = parser.parse_args()

    decision = evaluate_gate(
        round_id=args.round_id,
        iteration_dir=args.iteration_dir,
        results_root=args.results_root,
        verification_dir=args.verification_dir,
        observer_dir=args.observer_dir,
    )
    print(json.dumps(decision, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
