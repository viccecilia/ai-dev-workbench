"""
R002-3 Round Agent Dispatch Service

Purpose:
- Run the R002 multi-agent MVP for a task
- Inject CODEX_MULTI_AGENT_CONTEXT.md into runtime/codex/CODEX_CONTEXT.md
- Produce a single dispatch report for human / Workbench review

This service intentionally does NOT execute Codex directly.
It prepares the Codex handoff context and records the decision.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Tuple


PROJECT_ROOT = Path.cwd()
RUNTIME_ROOT = PROJECT_ROOT / "runtime"
MULTI_AGENT_ROOT = RUNTIME_ROOT / "multi_agent"
CODEX_ROOT = RUNTIME_ROOT / "codex"
DISPATCH_ROOT = RUNTIME_ROOT / "round_agent_dispatch"


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _read_json(path: Path) -> Dict[str, Any]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        return {"_read_error": str(exc), "_path": str(path)}


def _write_json(path: Path, data: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def _run_module(module: str, args: List[str]) -> Tuple[int, str, str]:
    cmd = [sys.executable, "-m", module] + args
    proc = subprocess.run(
        cmd,
        cwd=str(PROJECT_ROOT),
        text=True,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )
    return proc.returncode, proc.stdout, proc.stderr


def _ensure_required_service(module_file: Path, module_name: str) -> None:
    if not module_file.exists():
        raise FileNotFoundError(
            f"Required service not found: {module_file}\n"
            f"Please install/run the previous R002 package that provides {module_name}."
        )


def _build_dispatch_markdown(report: Dict[str, Any]) -> str:
    task_id = report.get("task_id", "UNKNOWN")
    recommendation = report.get("review_recommendation", "unknown")
    status = report.get("status", "unknown")
    generated_at = report.get("generated_at", _now())

    plan = report.get("execution_plan", {}) or {}
    review = report.get("review_report", {}) or {}

    steps = plan.get("steps") or plan.get("plan_steps") or []
    risks = plan.get("risks") or []
    checks = review.get("checks") or review.get("review_checks") or []

    lines: List[str] = []
    lines.append(f"# Round Agent Dispatch Report — {task_id}")
    lines.append("")
    lines.append(f"Generated: {generated_at}")
    lines.append("")
    lines.append("## Status")
    lines.append("")
    lines.append(f"- dispatch_status: `{status}`")
    lines.append(f"- reviewer_recommendation: `{recommendation}`")
    lines.append("")
    lines.append("## Pipeline")
    lines.append("")
    lines.append("```text")
    lines.append("task")
    lines.append("→ multi_agent_orchestrator_service")
    lines.append("→ CODEX_MULTI_AGENT_CONTEXT.md")
    lines.append("→ multi_agent_context_injector_service")
    lines.append("→ runtime/codex/CODEX_CONTEXT.md")
    lines.append("→ Codex handoff")
    lines.append("```")
    lines.append("")
    lines.append("## Planner Output")
    lines.append("")
    if steps:
        for idx, step in enumerate(steps, 1):
            if isinstance(step, dict):
                title = step.get("title") or step.get("name") or f"step {idx}"
                detail = step.get("detail") or step.get("description") or ""
                lines.append(f"{idx}. **{title}** — {detail}")
            else:
                lines.append(f"{idx}. {step}")
    else:
        lines.append("No explicit planner steps found.")
    lines.append("")
    lines.append("## Risks")
    lines.append("")
    if risks:
        for risk in risks:
            lines.append(f"- {risk}")
    else:
        lines.append("- No explicit risks recorded.")
    lines.append("")
    lines.append("## Reviewer Checks")
    lines.append("")
    if checks:
        for check in checks:
            lines.append(f"- {check}")
    else:
        lines.append("- No explicit reviewer checks found.")
    lines.append("")
    lines.append("## Output Files")
    lines.append("")
    for key, value in report.get("output_files", {}).items():
        lines.append(f"- {key}: `{value}`")
    lines.append("")
    lines.append("## Next Action")
    lines.append("")
    if recommendation == "pass_to_codex":
        lines.append("Codex can execute using the injected `runtime/codex/CODEX_CONTEXT.md`.")
    else:
        lines.append("Review the planner/reviewer output before passing this task to Codex.")
    lines.append("")
    return "\n".join(lines)


def dispatch(task_id: str, task_text: str, round_code: str = "R002", skip_planner: bool = False) -> Dict[str, Any]:
    _ensure_required_service(PROJECT_ROOT / "scripts" / "multi_agent_orchestrator_service.py", "multi_agent_orchestrator_service")
    _ensure_required_service(PROJECT_ROOT / "scripts" / "multi_agent_context_injector_service.py", "multi_agent_context_injector_service")

    DISPATCH_ROOT.mkdir(parents=True, exist_ok=True)
    task_multi_dir = MULTI_AGENT_ROOT / task_id
    task_dispatch_dir = DISPATCH_ROOT / task_id
    task_dispatch_dir.mkdir(parents=True, exist_ok=True)

    logs: List[Dict[str, Any]] = []

    if not skip_planner:
        rc, out, err = _run_module(
            "scripts.multi_agent_orchestrator_service",
            ["--task", task_id, "--task-text", task_text],
        )
        logs.append({"step": "multi_agent_orchestrator", "returncode": rc, "stdout": out, "stderr": err})
        if rc != 0:
            report = {
                "round": round_code,
                "task_id": task_id,
                "task_text": task_text,
                "status": "failed_at_multi_agent_orchestrator",
                "generated_at": _now(),
                "logs": logs,
            }
            _write_json(task_dispatch_dir / "round_agent_dispatch_report.json", report)
            return report

    rc, out, err = _run_module(
        "scripts.multi_agent_context_injector_service",
        ["--task", task_id],
    )
    logs.append({"step": "multi_agent_context_injector", "returncode": rc, "stdout": out, "stderr": err})
    if rc != 0:
        report = {
            "round": round_code,
            "task_id": task_id,
            "task_text": task_text,
            "status": "failed_at_context_injection",
            "generated_at": _now(),
            "logs": logs,
        }
        _write_json(task_dispatch_dir / "round_agent_dispatch_report.json", report)
        return report

    execution_plan = _read_json(task_multi_dir / "execution_plan.json")
    execution_result = _read_json(task_multi_dir / "execution_result.json")
    review_report = _read_json(task_multi_dir / "review_report.json")
    summary = _read_json(task_multi_dir / "multi_agent_summary.json")

    recommendation = (
        review_report.get("recommendation")
        or summary.get("recommendation")
        or execution_result.get("recommendation")
        or "unknown"
    )

    output_files = {
        "execution_plan": str(task_multi_dir / "execution_plan.json"),
        "execution_result": str(task_multi_dir / "execution_result.json"),
        "review_report": str(task_multi_dir / "review_report.json"),
        "codex_multi_agent_context": str(task_multi_dir / "CODEX_MULTI_AGENT_CONTEXT.md"),
        "codex_context": str(CODEX_ROOT / "CODEX_CONTEXT.md"),
        "dispatch_report_json": str(task_dispatch_dir / "round_agent_dispatch_report.json"),
        "dispatch_report_md": str(task_dispatch_dir / "ROUND_AGENT_DISPATCH_REPORT.md"),
    }

    status = "ready_for_codex" if recommendation == "pass_to_codex" else "needs_review_before_codex"

    report = {
        "round": round_code,
        "task_id": task_id,
        "task_text": task_text,
        "status": status,
        "review_recommendation": recommendation,
        "generated_at": _now(),
        "execution_plan": execution_plan,
        "execution_result": execution_result,
        "review_report": review_report,
        "multi_agent_summary": summary,
        "output_files": output_files,
        "logs": logs,
    }

    _write_json(task_dispatch_dir / "round_agent_dispatch_report.json", report)
    (task_dispatch_dir / "ROUND_AGENT_DISPATCH_REPORT.md").write_text(_build_dispatch_markdown(report), encoding="utf-8")

    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="R002-3 Round Agent Dispatch Service")
    parser.add_argument("--task", required=True, help="Task id, e.g. TASK-R002-002-DEMO")
    parser.add_argument("--task-text", required=True, help="Task text passed to planner")
    parser.add_argument("--round", default="R002", help="Round code")
    parser.add_argument("--skip-planner", action="store_true", help="Reuse existing multi-agent output and only inject/report")
    args = parser.parse_args()

    report = dispatch(
        task_id=args.task,
        task_text=args.task_text,
        round_code=args.round,
        skip_planner=args.skip_planner,
    )

    print("========== ROUND AGENT DISPATCH COMPLETE ==========")
    print(f"[ROUND] {report.get('round')}")
    print(f"[TASK] {report.get('task_id')}")
    print(f"[STATUS] {report.get('status')}")
    print(f"[RECOMMENDATION] {report.get('review_recommendation', 'unknown')}")
    for key, path in (report.get("output_files") or {}).items():
        print(f"[OK] {key}: {path}")

    if str(report.get("status", "")).startswith("failed"):
        sys.exit(1)


if __name__ == "__main__":
    main()
