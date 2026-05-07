from __future__ import annotations

from datetime import date

from scripts.workbench_db import run_execute, run_query


def create_daily_log(log_date: str, title: str, summary: str = '', related_task_code: str = '', related_order_ref: str = '', next_action: str = '') -> None:
    run_execute(
        """
        INSERT INTO daily_dev_logs (log_date, title, summary, related_task_code, related_order_ref, next_action, created_by)
        VALUES (?, ?, ?, ?, ?, ?, 'AI')
        """,
        (log_date, title.strip(), summary.strip(), related_task_code.strip(), related_order_ref.strip(), next_action.strip()),
    )


def get_logs_for_date(log_date: str | None = None):
    target = log_date or date.today().isoformat()
    return run_query('SELECT * FROM daily_dev_logs WHERE log_date=? ORDER BY created_at DESC, id DESC', (target,))
