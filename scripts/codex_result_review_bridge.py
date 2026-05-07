"""
R002-4 Codex Result Review Bridge

Purpose:
- Read a Codex result.json for a task
- Review whether the execution result is acceptable
- Produce a structured reviewer decision: pass / retry / archive
- Generate human-readable and machine-readable review reports

Usage:
  python -m scripts.codex_result_review_bridge --task TASK-R002-003-DEMO
  python -m scripts.codex_result_review_bridge --task TASK-R002-003-DEMO --result-path runtime/results/TASK-R002-003-DEMO/result.json
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


ROUND_CODE = "R002"
DEFAULT_RUNTIME_ROOT = Path("runtime")
DEFAULT_REVIEW_ROOT = Path("runtime/codex_result_review")


@dataclass
class ReviewDecision:
    round: str
    task: str
    status: str
    recommendation: str
    confidence: int
    result_path: str
    reasons: List[str]
    missing_fields: List[str]
    next_action: str
    reviewed_at: str


def _now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _read_json(path: Path) -> Dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"result.json not found: {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON file: {path} :: {exc}") from exc


def _find_result_path(task: str, explicit: Optional[str]) -> Path:
    if explicit:
        return Path(explicit)

    candidates = [
        Path("runtime/results") / task / "result.json",
        Path("runtime/codex/results") / task / "result.json",
        Path("runtime/codex") / task / "result.json",
        Path("worktrees") / task.lower() / "result.json",
        Path("worktrees") / task / "result.json",
    ]
    for p in candidates:
        if p.exists():
            return p

    # Return the most standard expected location so the error is actionable.
    return candidates[0]


def _extract_status(result: Dict[str, Any]) -> str:
    raw = str(
        result.get("status")
        or result.get("result")
        or result.get("verification_status")
        or result.get("outcome")
        or ""
    ).lower()
    if raw in {"passed", "pass", "success", "ok", "completed", "done"}:
        return "passed"
    if raw in {"failed", "fail", "error", "blocked"}:
        return "failed"
    return "unknown"


def _has_changed_files(result: Dict[str, Any]) -> bool:
    for key in ["changed_files", "files_changed", "modified_files", "created_files"]:
        value = result.get(key)
        if isinstance(value, list) and len(value) > 0:
            return True
    return False


def review_codex_result(task: str, result_path: Path) -> ReviewDecision:
    result = _read_json(result_path)

    missing: List[str] = []
    reasons: List[str] = []

    status = _extract_status(result)
    if status == "passed":
        reasons.append("Codex reported a successful execution status.")
    elif status == "failed":
        reasons.append("Codex reported a failed execution status.")
    else:
        missing.append("status/result/outcome")
        reasons.append("Codex result does not expose a clear pass/fail status.")

    if _has_changed_files(result):
        reasons.append("Result includes changed or created files.")
    else:
        # Some tasks are analysis-only, so this is not always a failure.
        reasons.append("No changed_files/created_files evidence found; acceptable only for analysis-only tasks.")

    verification = result.get("verification") or result.get("tests") or result.get("test_results")
    if verification:
        reasons.append("Verification or test evidence is present.")
    else:
        missing.append("verification/tests/test_results")
        reasons.append("No explicit verification evidence found.")

    deviation_reason = result.get("deviation_reason") or result.get("notes") or result.get("summary")
    if deviation_reason:
        reasons.append("Execution summary or deviation explanation is present.")
    else:
        missing.append("summary/notes/deviation_reason")

    if status == "passed" and len(missing) == 0:
        recommendation = "archive"
        review_status = "approved"
        confidence = 90
        next_action = "Archive the result and include it in round memory."
    elif status == "passed" and "verification/tests/test_results" in missing:
        recommendation = "pass_with_warning"
        review_status = "approved_with_warning"
        confidence = 72
        next_action = "Accept the result, but request stronger verification evidence in future Codex result.json files."
    elif status == "failed":
        recommendation = "retry"
        review_status = "needs_retry"
        confidence = 88
        next_action = "Send the task back through planner/reviewer with the Codex failure details included."
    else:
        recommendation = "retry_review"
        review_status = "insufficient_evidence"
        confidence = 55
        next_action = "Ask Codex or the execution layer to produce a clearer result.json before archiving."

    return ReviewDecision(
        round=ROUND_CODE,
        task=task,
        status=review_status,
        recommendation=recommendation,
        confidence=confidence,
        result_path=str(result_path),
        reasons=reasons,
        missing_fields=missing,
        next_action=next_action,
        reviewed_at=_now_iso(),
    )


def _write_markdown(decision: ReviewDecision, out_path: Path) -> None:
    lines = [
        f"# Codex Result Review — {decision.task}",
        "",
        f"- Round: `{decision.round}`",
        f"- Status: `{decision.status}`",
        f"- Recommendation: `{decision.recommendation}`",
        f"- Confidence: `{decision.confidence}`",
        f"- Result Path: `{decision.result_path}`",
        f"- Reviewed At: `{decision.reviewed_at}`",
        "",
        "## Reasons",
        "",
    ]
    lines.extend([f"- {r}" for r in decision.reasons])
    lines.extend(["", "## Missing Fields", ""])
    if decision.missing_fields:
        lines.extend([f"- `{m}`" for m in decision.missing_fields])
    else:
        lines.append("- None")
    lines.extend(["", "## Next Action", "", decision.next_action, ""])
    out_path.write_text("\n".join(lines), encoding="utf-8")


def run(task: str, result_path_arg: Optional[str]) -> Dict[str, str]:
    result_path = _find_result_path(task, result_path_arg)
    decision = review_codex_result(task, result_path)

    out_dir = DEFAULT_REVIEW_ROOT / task
    out_dir.mkdir(parents=True, exist_ok=True)

    json_path = out_dir / "codex_result_review.json"
    md_path = out_dir / "CODEX_RESULT_REVIEW.md"

    json_path.write_text(json.dumps(asdict(decision), ensure_ascii=False, indent=2), encoding="utf-8")
    _write_markdown(decision, md_path)

    print("========== CODEX RESULT REVIEW COMPLETE ==========")
    print(f"[ROUND] {decision.round}")
    print(f"[TASK] {decision.task}")
    print(f"[STATUS] {decision.status}")
    print(f"[RECOMMENDATION] {decision.recommendation}")
    print(f"[CONFIDENCE] {decision.confidence}")
    print(f"[OK] review_json: {json_path.resolve()}")
    print(f"[OK] review_md: {md_path.resolve()}")

    return {
        "review_json": str(json_path),
        "review_md": str(md_path),
        "recommendation": decision.recommendation,
        "status": decision.status,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="R002-4 Codex Result Review Bridge")
    parser.add_argument("--task", required=True, help="Task id, e.g. TASK-R002-003-DEMO")
    parser.add_argument("--result-path", default=None, help="Optional explicit path to Codex result.json")
    args = parser.parse_args()
    run(args.task, args.result_path)


if __name__ == "__main__":
    main()
