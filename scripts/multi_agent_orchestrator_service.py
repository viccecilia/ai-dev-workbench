# -*- coding: utf-8 -*-
"""
R002-1 Multi-Agent Layer MVP

Goal:
    Add a lightweight multi-agent workflow on top of the existing Workbench pipeline.

Flow:
    task
    -> Planner Agent
    -> execution_plan.json
    -> Executor Agent
    -> execution_result.json
    -> Reviewer Agent
    -> review_report.json

This MVP does NOT replace Codex.
It prepares structured planning / execution / review artifacts so Codex and Verification
can consume clearer context.

Usage:
    python -m scripts.multi_agent_orchestrator_service --task TASK-R002-001-DEMO
    python -m scripts.multi_agent_orchestrator_service --task TASK-R002-001-DEMO --task-text "Fix import error in Python service"
"""

from __future__ import annotations

import argparse
import json
import os
import sqlite3
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


ROOT = Path(__file__).resolve().parents[1]
RUNTIME_DIR = ROOT / "runtime" / "multi_agent"
MEMORY_AGENT_DIR = ROOT / "memory" / "agents"
DB_PATH = ROOT / "runtime" / "dev_console.db"


def now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


def ensure_dirs() -> None:
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
    MEMORY_AGENT_DIR.mkdir(parents=True, exist_ok=True)


def safe_write_json(path: Path, data: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def safe_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def load_task_from_db(task_id: str) -> Optional[Dict[str, Any]]:
    """
    Best-effort task loader.

    The project has evolved across rounds, so this function intentionally checks
    a few common task tables/columns without assuming a single rigid schema.
    """
    if not DB_PATH.exists():
        return None

    candidates = [
        ("dev_tasks", "task_id"),
        ("tasks", "task_id"),
        ("task_queue", "task_id"),
    ]

    try:
        conn = sqlite3.connect(str(DB_PATH))
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()

        for table, id_col in candidates:
            try:
                cur.execute(
                    f"SELECT * FROM {table} WHERE {id_col} = ? LIMIT 1",
                    (task_id,),
                )
                row = cur.fetchone()
                if row:
                    return dict(row)
            except sqlite3.Error:
                continue
    except sqlite3.Error:
        return None
    finally:
        try:
            conn.close()
        except Exception:
            pass

    return None


def extract_task_text(task_id: str, explicit_text: str = "") -> str:
    if explicit_text.strip():
        return explicit_text.strip()

    row = load_task_from_db(task_id)
    if not row:
        return f"Task {task_id}: no DB task detail found. Use existing Workbench context and selected skills."

    parts = []
    for key in ["title", "task_title", "name", "summary", "description", "task_text", "content"]:
        value = row.get(key)
        if value:
            parts.append(str(value))

    return "\n".join(parts).strip() or f"Task {task_id}: DB row found but no readable text columns detected."


@dataclass
class PlannerAgent:
    name: str = "planner_agent"
    role: str = "Break task into safe, verifiable engineering steps."

    def run(self, task_id: str, task_text: str) -> Dict[str, Any]:
        lower = task_text.lower()

        risks: List[str] = []
        if any(x in lower for x in ["delete", "drop table", "remove database", "rm -rf"]):
            risks.append("Potential destructive operation detected. Require explicit backup / dry-run plan.")
        if any(x in lower for x in ["schema", "migration", "database", "sqlite"]):
            risks.append("Database/schema change may require migration and rollback notes.")
        if any(x in lower for x in ["ui", "css", "streamlit"]):
            risks.append("UI changes require screenshot/manual visual verification.")

        steps = [
            {
                "step_id": "PLAN-001",
                "title": "Read task context",
                "owner": "executor_agent",
                "expected_output": "Identify target files, existing behavior, and intended behavior.",
            },
            {
                "step_id": "PLAN-002",
                "title": "Apply minimal implementation",
                "owner": "executor_agent",
                "expected_output": "Small patch with clear scope and no unrelated rewrites.",
            },
            {
                "step_id": "PLAN-003",
                "title": "Run verification",
                "owner": "executor_agent",
                "expected_output": "Command output, error log, or reason verification was not runnable.",
            },
            {
                "step_id": "PLAN-004",
                "title": "Produce reviewable result",
                "owner": "reviewer_agent",
                "expected_output": "Review report with pass/fail/retry recommendation.",
            },
        ]

        return {
            "round": "R002",
            "task_id": task_id,
            "agent": self.name,
            "role": self.role,
            "created_at": now_iso(),
            "task_text": task_text,
            "plan_status": "created",
            "risk_flags": risks,
            "execution_steps": steps,
            "acceptance_criteria": [
                "Implementation scope is minimal and traceable to the task.",
                "Result includes modified files or explicit no-op reason.",
                "Verification command/result is recorded.",
                "Reviewer can decide pass/fail/retry without guessing.",
            ],
        }


@dataclass
class ExecutorAgent:
    name: str = "executor_agent"
    role: str = "Execute or prepare execution context based on the plan."

    def run(self, task_id: str, plan: Dict[str, Any]) -> Dict[str, Any]:
        """
        MVP behavior:
            The executor does not directly mutate user project code.
            It creates a structured execution package for Codex / existing Workbench executor.
        """
        codex_context = build_codex_context(task_id, plan)
        context_path = RUNTIME_DIR / task_id / "CODEX_MULTI_AGENT_CONTEXT.md"
        safe_write_text(context_path, codex_context)

        return {
            "round": "R002",
            "task_id": task_id,
            "agent": self.name,
            "role": self.role,
            "created_at": now_iso(),
            "execution_status": "prepared",
            "mutation_policy": "no_direct_project_mutation_in_mvp",
            "outputs": {
                "codex_multi_agent_context": str(context_path),
            },
            "notes": [
                "This MVP prepares execution context rather than replacing Codex.",
                "Codex should consume the plan, selected skills, and existing CODEX_CONTEXT.md.",
            ],
        }


@dataclass
class ReviewerAgent:
    name: str = "reviewer_agent"
    role: str = "Independently review plan/execution artifacts and recommend pass/fail/retry."

    def run(self, task_id: str, plan: Dict[str, Any], execution: Dict[str, Any]) -> Dict[str, Any]:
        issues: List[str] = []

        if not plan.get("execution_steps"):
            issues.append("Planner produced no execution steps.")
        if not plan.get("acceptance_criteria"):
            issues.append("Planner produced no acceptance criteria.")
        if execution.get("execution_status") not in {"prepared", "completed"}:
            issues.append("Executor did not produce a valid execution status.")
        if not execution.get("outputs", {}).get("codex_multi_agent_context"):
            issues.append("Executor did not produce CODEX_MULTI_AGENT_CONTEXT.md.")

        recommendation = "pass_to_codex" if not issues else "retry_planning"

        return {
            "round": "R002",
            "task_id": task_id,
            "agent": self.name,
            "role": self.role,
            "created_at": now_iso(),
            "review_status": "completed",
            "recommendation": recommendation,
            "issues": issues,
            "next_action": (
                "Send CODEX_MULTI_AGENT_CONTEXT.md into the existing Codex execution pipeline."
                if recommendation == "pass_to_codex"
                else "Re-run planner with clearer task text or inspect task schema."
            ),
        }


def build_codex_context(task_id: str, plan: Dict[str, Any]) -> str:
    lines = [
        f"# CODEX MULTI-AGENT CONTEXT — {task_id}",
        "",
        "## Role Boundary",
        "",
        "Workbench is now using a lightweight multi-agent layer.",
        "",
        "- Planner Agent: decomposes the task.",
        "- Executor Agent: prepares execution context.",
        "- Reviewer Agent: checks whether the plan is actionable.",
        "",
        "Codex remains the implementation engine.",
        "",
        "## Task Text",
        "",
        plan.get("task_text", ""),
        "",
        "## Risk Flags",
        "",
    ]

    risk_flags = plan.get("risk_flags") or []
    if risk_flags:
        lines.extend([f"- {x}" for x in risk_flags])
    else:
        lines.append("- None detected.")

    lines.extend(["", "## Execution Steps", ""])

    for step in plan.get("execution_steps", []):
        lines.extend(
            [
                f"### {step.get('step_id')} — {step.get('title')}",
                "",
                f"- Owner: {step.get('owner')}",
                f"- Expected output: {step.get('expected_output')}",
                "",
            ]
        )

    lines.extend(["## Acceptance Criteria", ""])
    for item in plan.get("acceptance_criteria", []):
        lines.append(f"- {item}")

    lines.extend(
        [
            "",
            "## Codex Instruction",
            "",
            "Use this plan as guidance, not a hard cage.",
            "If engineering reality requires deviation, explain the reason in result.json.",
            "Prefer minimal patches and record verification evidence.",
            "",
        ]
    )

    return "\n".join(lines)


def run_multi_agent(task_id: str, task_text: str = "") -> Dict[str, Any]:
    ensure_dirs()

    resolved_task_text = extract_task_text(task_id, task_text)
    out_dir = RUNTIME_DIR / task_id
    out_dir.mkdir(parents=True, exist_ok=True)

    planner = PlannerAgent()
    executor = ExecutorAgent()
    reviewer = ReviewerAgent()

    plan = planner.run(task_id=task_id, task_text=resolved_task_text)
    safe_write_json(out_dir / "execution_plan.json", plan)

    execution = executor.run(task_id=task_id, plan=plan)
    safe_write_json(out_dir / "execution_result.json", execution)

    review = reviewer.run(task_id=task_id, plan=plan, execution=execution)
    safe_write_json(out_dir / "review_report.json", review)

    summary = {
        "round": "R002",
        "task_id": task_id,
        "created_at": now_iso(),
        "status": "completed",
        "recommendation": review.get("recommendation"),
        "outputs": {
            "execution_plan": str(out_dir / "execution_plan.json"),
            "execution_result": str(out_dir / "execution_result.json"),
            "review_report": str(out_dir / "review_report.json"),
            "codex_multi_agent_context": execution.get("outputs", {}).get("codex_multi_agent_context"),
        },
    }

    safe_write_json(out_dir / "multi_agent_summary.json", summary)
    update_agent_registry(summary)

    return summary


def update_agent_registry(summary: Dict[str, Any]) -> None:
    registry_path = MEMORY_AGENT_DIR / "agent_registry.json"

    if registry_path.exists():
        try:
            registry = json.loads(registry_path.read_text(encoding="utf-8"))
        except Exception:
            registry = {}
    else:
        registry = {}

    registry.setdefault("agents", {
        "planner_agent": {
            "role": "Break task into safe, verifiable engineering steps.",
            "status": "active_mvp",
        },
        "executor_agent": {
            "role": "Prepare execution context for Codex / existing Workbench executor.",
            "status": "active_mvp",
        },
        "reviewer_agent": {
            "role": "Review plan/execution artifacts and recommend pass/fail/retry.",
            "status": "active_mvp",
        },
    })

    registry.setdefault("runs", [])
    registry["runs"].append({
        "round": summary.get("round"),
        "task_id": summary.get("task_id"),
        "created_at": summary.get("created_at"),
        "recommendation": summary.get("recommendation"),
    })

    safe_write_json(registry_path, registry)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", required=True, help="Task id, e.g. TASK-R002-001-DEMO")
    parser.add_argument("--task-text", default="", help="Optional direct task text")
    args = parser.parse_args()

    summary = run_multi_agent(task_id=args.task, task_text=args.task_text)

    print("========== MULTI AGENT MVP COMPLETE ==========")
    print(f"[ROUND] {summary['round']}")
    print(f"[TASK] {summary['task_id']}")
    print(f"[RECOMMENDATION] {summary['recommendation']}")
    for name, path in summary["outputs"].items():
        print(f"[OK] {name}: {path}")


if __name__ == "__main__":
    main()
