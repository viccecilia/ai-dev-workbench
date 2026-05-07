from __future__ import annotations

import sqlite3
from pathlib import Path

from scripts.phase_goal_service import add_phase_execution_log
from scripts.ai_fix_loop_service import auto_fix_loop

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "runtime" / "dev_console.db"


def _conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def get_next_task(phase_code: str):
    conn = _conn()
    try:
        cur = conn.cursor()

        cur.execute("""
        SELECT p.task_code, d.title, d.related_files, d.tests_to_run
        FROM phase_goal_tasks p
        LEFT JOIN dev_tasks d
        ON p.task_code = d.task_code
        WHERE p.phase_code = ?
        AND p.status NOT IN ('done','skipped')
        ORDER BY p.sequence_no ASC
        LIMIT 1
        """, (phase_code,))

        row = cur.fetchone()
        return dict(row) if row else None

    finally:
        conn.close()


def mark_done(task_code: str):

    conn = _conn()
    try:
        cur = conn.cursor()

        cur.execute("""
        UPDATE phase_goal_tasks
        SET status='done',updated_at=CURRENT_TIMESTAMP
        WHERE task_code=?
        """, (task_code,))

        conn.commit()

    finally:
        conn.close()


def run_one_task(phase_code: str, project_root: str):

    task = get_next_task(phase_code)

    if not task:
        return {"status": "finished"}

    file = task["related_files"]

    result = auto_fix_loop(
        project_root=project_root,
        target_file=file,
        task_title=task["title"],
        max_rounds=2
    )

    if result.get("ok"):
        mark_done(task["task_code"])

    add_phase_execution_log(
        phase_code=phase_code,
        task_code=task["task_code"],
        action_type="task_run",
        result_summary=str(result),
        is_success=result.get("ok", False),
    )

    return result