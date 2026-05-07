from __future__ import annotations

from scripts.workbench_db import run_execute, run_query
from scripts.task_service import list_tasks_by_round, update_task_status


def enqueue_round_tasks(round_code: str) -> int:
    tasks = list_tasks_by_round(round_code)
    count = 0
    for task in tasks:
        task_code = task['task_code']
        existing = run_query('SELECT id FROM dev_task_queue WHERE task_code = ? LIMIT 1', (task_code,))
        if existing:
            continue
        run_execute(
            """
            INSERT INTO dev_task_queue(task_code, round_code, queue_status)
            VALUES (?, ?, ?)
            """,
            (task_code, round_code, 'queued')
        )
        update_task_status(task_code, 'queued')
        count += 1
    return count


def list_queue_tasks(round_code: str = '') -> list[dict]:
    if round_code:
        rows = run_query('SELECT * FROM dev_task_queue WHERE round_code = ? ORDER BY id ASC', (round_code,))
    else:
        rows = run_query('SELECT * FROM dev_task_queue ORDER BY id ASC')
    return [dict(r) for r in rows]


def get_next_pending_task(round_code: str = '') -> dict | None:
    if round_code:
        rows = run_query(
            """
            SELECT q.*, t.title, t.agent_type, t.priority
            FROM dev_task_queue q
            LEFT JOIN dev_tasks t ON t.task_code = q.task_code
            WHERE q.round_code = ? AND q.queue_status = 'queued'
            ORDER BY q.id ASC
            LIMIT 1
            """,
            (round_code,),
        )
    else:
        rows = run_query(
            """
            SELECT q.*, t.title, t.agent_type, t.priority
            FROM dev_task_queue q
            LEFT JOIN dev_tasks t ON t.task_code = q.task_code
            WHERE q.queue_status = 'queued'
            ORDER BY q.id ASC
            LIMIT 1
            """
        )
    return dict(rows[0]) if rows else None


def mark_task_running(task_code: str) -> int:
    run_execute('UPDATE dev_task_queue SET queue_status = ?, updated_at = CURRENT_TIMESTAMP WHERE task_code = ?', ('running', task_code))
    return update_task_status(task_code, 'running')


def mark_task_finished(task_code: str, final_status: str) -> int:
    run_execute('UPDATE dev_task_queue SET queue_status = ?, updated_at = CURRENT_TIMESTAMP WHERE task_code = ?', (final_status, task_code))
    return update_task_status(task_code, final_status)
