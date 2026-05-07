
from __future__ import annotations

import sqlite3
from pathlib import Path

from scripts.phase_goal_service import add_phase_task

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "runtime" / "dev_console.db"


def _conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def plan_phase_tasks_from_dev_tasks(phase_code: str, priority_prefix: str = "TASK-P0-") -> dict:
    conn = _conn()
    inserted = 0
    tasks = []
    try:
        cur = conn.cursor()
        cur.execute("""
        SELECT task_code, title, priority, status
        FROM dev_tasks
        WHERE task_code LIKE ?
        ORDER BY task_code ASC
        """, (f"{priority_prefix}%",))
        tasks = [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()

    for idx, task in enumerate(tasks, start=1):
        add_phase_task(
            phase_code=phase_code,
            task_code=task["task_code"],
            sequence_no=idx,
            dependency_tasks=[],
            auto_mode="semi_auto",
            status="pending",
        )
        inserted += 1

    return {
        "phase_code": phase_code,
        "source_prefix": priority_prefix,
        "tasks_count": len(tasks),
        "inserted": inserted,
        "task_codes": [t["task_code"] for t in tasks],
    }
