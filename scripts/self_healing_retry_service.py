# scripts/self_healing_retry_service.py
# R002-6 Self-Healing Retry Layer
#
# Goal:
#   Turn Reviewer / artifact review outcomes into retry strategies.
#
# Input candidates:
#   runtime/codex_result_review/{task}/codex_result_review.json
#   runtime/results/{task}/verification.json
#   runtime/results/{task}/result.json
#
# Output:
#   runtime/retry/{task}/retry_plan.json
#   runtime/retry/{task}/RETRY_PLAN.md
#
# This service does NOT execute Codex directly.
# It creates a deterministic retry decision and a next-dispatch instruction
# that can be consumed by R002 dispatch services later.

from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


ROOT = Path(__file__).resolve().parents[1]


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _read_json(path: Path) -> Optional[Dict[str, Any]]:
    if not path.exists():
        return None
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as exc:
        return {
            "_read_error": str(exc),
            "_path": str(path),
        }


def _write_json(path: Path, data: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def load_review_context(task: str) -> Dict[str, Any]:
    review_path = ROOT / "runtime" / "codex_result_review" / task / "codex_result_review.json"
    artifact_verification_path = ROOT / "runtime" / "results" / task / "verification.json"
    artifact_result_path = ROOT / "runtime" / "results" / task / "result.json"
    dispatch_report_path = ROOT / "runtime" / "round_agent_dispatch" / task / "round_agent_dispatch_report.json"

    return {
        "task": task,
        "paths": {
            "codex_result_review": str(review_path),
            "artifact_verification": str(artifact_verification_path),
            "artifact_result": str(artifact_result_path),
            "dispatch_report": str(dispatch_report_path),
        },
        "codex_result_review": _read_json(review_path),
        "artifact_verification": _read_json(artifact_verification_path),
        "artifact_result": _read_json(artifact_result_path),
        "dispatch_report": _read_json(dispatch_report_path),
    }


def _stringify_blob(data: Any) -> str:
    try:
        return json.dumps(data, ensure_ascii=False, indent=2).lower()
    except Exception:
        return str(data).lower()


def infer_retry_reason(ctx: Dict[str, Any]) -> List[str]:
    reasons: List[str] = []
    blob = _stringify_blob(ctx)

    if "pending_codex_execution" in blob:
        reasons.append("codex_execution_missing")
    if "result.json not found" in blob or "not found" in blob:
        reasons.append("missing_execution_artifact")
    if "failed" in blob or '"pass": false' in blob or '"passed": false' in blob:
        reasons.append("review_failed")
    if "test" in blob and ("missing" in blob or "failed" in blob):
        reasons.append("test_or_verification_gap")
    if "context" in blob and ("missing" in blob or "insufficient" in blob):
        reasons.append("context_gap")
    if "patch" in blob and ("empty" in blob or "missing" in blob):
        reasons.append("patch_gap")

    if not reasons:
        reasons.append("no_retry_needed_or_unknown")

    # Preserve order while deduplicating
    out: List[str] = []
    for r in reasons:
        if r not in out:
            out.append(r)
    return out


def choose_retry_strategy(reasons: List[str]) -> Dict[str, Any]:
    if "codex_execution_missing" in reasons:
        return {
            "strategy": "execute_codex_first",
            "severity": "normal",
            "description": "A standard artifact contract exists, but the real Codex execution result is still pending.",
            "next_action": "run_codex_or_executor",
            "should_redispatch": False,
            "should_regenerate_context": False,
        }

    if "missing_execution_artifact" in reasons:
        return {
            "strategy": "standardize_artifacts_then_review",
            "severity": "normal",
            "description": "Execution output exists in an unknown location or is missing. Standardize artifacts before review.",
            "next_action": "run_codex_execution_artifact_service",
            "should_redispatch": False,
            "should_regenerate_context": False,
        }

    if "context_gap" in reasons:
        return {
            "strategy": "regenerate_context_and_redispatch",
            "severity": "high",
            "description": "The failure appears related to missing or insufficient context.",
            "next_action": "rerun_round_agent_dispatch",
            "should_redispatch": True,
            "should_regenerate_context": True,
        }

    if "test_or_verification_gap" in reasons:
        return {
            "strategy": "add_or_rerun_verification",
            "severity": "medium",
            "description": "The failure appears related to tests or verification coverage.",
            "next_action": "rerun_verification_or_create_smoke_test",
            "should_redispatch": True,
            "should_regenerate_context": False,
        }

    if "patch_gap" in reasons:
        return {
            "strategy": "rebuild_execution_plan",
            "severity": "medium",
            "description": "Patch artifact is missing or empty; rebuild the execution plan before handing off.",
            "next_action": "rerun_planner_then_dispatch",
            "should_redispatch": True,
            "should_regenerate_context": True,
        }

    if "review_failed" in reasons:
        return {
            "strategy": "reviewer_guided_retry",
            "severity": "medium",
            "description": "Reviewer rejected or warned on the result; retry with reviewer findings injected.",
            "next_action": "inject_review_feedback_and_redispatch",
            "should_redispatch": True,
            "should_regenerate_context": True,
        }

    return {
        "strategy": "archive_or_manual_review",
        "severity": "low",
        "description": "No clear retry reason was found. Archive if passed, otherwise inspect manually.",
        "next_action": "manual_review_or_archive",
        "should_redispatch": False,
        "should_regenerate_context": False,
    }


def build_retry_prompt(task: str, reasons: List[str], strategy: Dict[str, Any]) -> str:
    return f"""Retry task `{task}` using strategy `{strategy['strategy']}`.

Reasons:
{chr(10).join(f"- {r}" for r in reasons)}

Instructions:
- Do not repeat completed work.
- Use existing CODEX_CONTEXT.md and CODEX_MULTI_AGENT_CONTEXT.md when available.
- If context is insufficient, regenerate context before execution.
- Write final execution artifacts to runtime/results/{task}/.
- Ensure result.json, patch.diff, logs.txt, and verification.json exist.
"""


def create_retry_plan(task: str, force: bool = False) -> Dict[str, Any]:
    ctx = load_review_context(task)
    reasons = infer_retry_reason(ctx)
    strategy = choose_retry_strategy(reasons)
    retry_prompt = build_retry_prompt(task, reasons, strategy)

    status = "retry_required"
    if strategy["strategy"] == "archive_or_manual_review":
        status = "manual_review"
    if strategy["strategy"] == "execute_codex_first":
        status = "waiting_for_codex_execution"

    plan = {
        "schema_version": "r002_6",
        "round": "R002",
        "task": task,
        "created_at": _now(),
        "status": status,
        "retry_reasons": reasons,
        "strategy": strategy,
        "retry_prompt": retry_prompt,
        "inputs": ctx["paths"],
        "force": force,
        "next_commands": build_next_commands(task, strategy),
    }

    out_dir = ROOT / "runtime" / "retry" / task
    _write_json(out_dir / "retry_plan.json", plan)
    _write_text(out_dir / "RETRY_PLAN.md", render_retry_md(plan))
    return plan


def build_next_commands(task: str, strategy: Dict[str, Any]) -> List[str]:
    s = strategy["strategy"]

    if s == "execute_codex_first":
        return [
            f"# Run Codex or your executor for {task}, then update runtime/results/{task}/result.json",
            f"python -m scripts.codex_result_review_bridge --task {task} --result-path runtime/results/{task}/result.json",
        ]

    if s == "standardize_artifacts_then_review":
        return [
            f"python -m scripts.codex_execution_artifact_service --task {task}",
            f"python -m scripts.codex_result_review_bridge --task {task} --result-path runtime/results/{task}/result.json",
        ]

    if s in {"regenerate_context_and_redispatch", "rebuild_execution_plan", "reviewer_guided_retry"}:
        return [
            f"python -m scripts.round_agent_dispatch_service --task {task} --task-text \"Retry task {task} with reviewer feedback\"",
            f"python -m scripts.codex_execution_artifact_service --task {task}",
            f"python -m scripts.codex_result_review_bridge --task {task} --result-path runtime/results/{task}/result.json",
        ]

    if s == "add_or_rerun_verification":
        return [
            f"# Add or rerun verification for {task}",
            f"python -m scripts.codex_execution_artifact_service --task {task}",
            f"python -m scripts.codex_result_review_bridge --task {task} --result-path runtime/results/{task}/result.json",
        ]

    return [
        f"# Manual review recommended for {task}",
    ]


def render_retry_md(plan: Dict[str, Any]) -> str:
    commands = "\n".join(f"```powershell\n{cmd}\n```" for cmd in plan["next_commands"])
    reasons = "\n".join(f"- {r}" for r in plan["retry_reasons"])

    return f"""# Self-Healing Retry Plan

## Round

R002-6

## Task

`{plan['task']}`

## Status

`{plan['status']}`

## Strategy

`{plan['strategy']['strategy']}`

## Severity

`{plan['strategy']['severity']}`

## Description

{plan['strategy']['description']}

## Retry Reasons

{reasons}

## Next Action

`{plan['strategy']['next_action']}`

## Retry Prompt

```text
{plan['retry_prompt']}
```

## Suggested Commands

{commands}
"""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", required=True)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    plan = create_retry_plan(args.task, force=args.force)

    out_dir = ROOT / "runtime" / "retry" / args.task
    print("========== SELF HEALING RETRY PLAN COMPLETE ==========")
    print("[ROUND] R002")
    print(f"[TASK] {args.task}")
    print(f"[STATUS] {plan['status']}")
    print(f"[STRATEGY] {plan['strategy']['strategy']}")
    print(f"[NEXT_ACTION] {plan['strategy']['next_action']}")
    print(f"[OK] retry_plan: {out_dir / 'retry_plan.json'}")
    print(f"[OK] retry_plan_md: {out_dir / 'RETRY_PLAN.md'}")


if __name__ == "__main__":
    main()
