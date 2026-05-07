from __future__ import annotations

from scripts.workbench_db import run_execute, run_query


def add_task(
    task_code: str,
    title: str,
    round_code: str = '',
    blueprint_code: str = '',
    description: str = '',
    priority: str = 'medium',
    status: str = 'pending',
    agent_type: str = '',
    owner: str = 'Codex',
    related_files: str = '',
    tests_to_run: str = '',
    done_definition: str = '',
    md_path: str = '',
    created_by: str = 'system'
):
    return run_execute(
        """
        INSERT OR IGNORE INTO dev_tasks(
            task_code, round_code, blueprint_code, title, description,
            priority, status, agent_type, owner, related_files,
            tests_to_run, done_definition, md_path, created_by
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            task_code, round_code, blueprint_code, title, description,
            priority, status, agent_type, owner, related_files,
            tests_to_run, done_definition, md_path, created_by,
        )
    )


def list_tasks(round_code: str | None = None) -> list[dict]:
    if round_code:
        rows = run_query(
            """
            SELECT * FROM dev_tasks
            WHERE round_code = ?
            ORDER BY id ASC
            """,
            (round_code,),
        )
    else:
        rows = run_query('SELECT * FROM dev_tasks ORDER BY id ASC')
    return [dict(r) for r in rows]


def list_tasks_by_round(round_code: str) -> list[dict]:
    return list_tasks(round_code)


def update_task_status(task_code: str, status: str) -> int:
    return run_execute(
        """
        UPDATE dev_tasks
        SET status = ?, updated_at = CURRENT_TIMESTAMP
        WHERE task_code = ?
        """,
        (status, task_code)
    )


def get_task_by_code(task_code: str) -> dict | None:
    rows = run_query('SELECT * FROM dev_tasks WHERE task_code = ? LIMIT 1', (task_code,))
    return dict(rows[0]) if rows else None


def get_task(task_code: str) -> dict | None:
    return get_task_by_code(task_code)
