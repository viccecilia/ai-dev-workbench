from __future__ import annotations

import json

from scripts.workbench_db import run_execute, run_query


def set_runtime_state(run_status: str, round_code: str = '', task_code: str = '', current_action: str = '', progress_pct: float = 0, message: str = '', payload: dict | None = None) -> None:
    payload_json = json.dumps(payload or {}, ensure_ascii=False)
    run_execute(
        """
        UPDATE runtime_control
        SET run_status=?, round_code=?, task_code=?, current_action=?, progress_pct=?, message=?, payload_json=?, updated_at=CURRENT_TIMESTAMP
        WHERE id=1
        """,
        (run_status, round_code, task_code, current_action, progress_pct, message, payload_json),
    )


def get_runtime_state() -> dict:
    rows = run_query('SELECT * FROM runtime_control WHERE id = 1')
    return dict(rows[0]) if rows else {}


def append_runtime_log(level: str = 'info', round_code: str = '', task_code: str = '', action_type: str = '', message: str = '', payload: dict | None = None) -> None:
    payload_json = json.dumps(payload or {}, ensure_ascii=False)
    run_execute(
        'INSERT INTO runtime_logs(level, round_code, task_code, action_type, message, payload_json) VALUES (?, ?, ?, ?, ?, ?)',
        (level, round_code, task_code, action_type, message, payload_json),
    )


def list_runtime_logs(limit: int = 100) -> list[dict]:
    rows = run_query('SELECT * FROM runtime_logs ORDER BY id DESC LIMIT ?', (limit,))
    return [dict(r) for r in rows]


def request_stop() -> None:
    run_execute('UPDATE runtime_control SET stop_requested = 1, updated_at=CURRENT_TIMESTAMP WHERE id=1')


def clear_stop_request() -> None:
    run_execute('UPDATE runtime_control SET stop_requested = 0, updated_at=CURRENT_TIMESTAMP WHERE id=1')


def should_stop() -> bool:
    rows = run_query('SELECT stop_requested FROM runtime_control WHERE id = 1')
    return bool(rows and rows[0]['stop_requested'])
