from __future__ import annotations

from scripts.workbench_db import run_execute, run_query

ROUND_STATUSES = ['planned', 'queued', 'running', 'awaiting_verification', 'passed', 'partial_pass', 'failed']


def create_round(round_code: str, title: str, blueprint_code: str = '', goal: str = '', acceptance: str = '', risk: str = '') -> None:
    run_execute(
        'INSERT INTO dev_rounds(round_code, blueprint_code, title, goal, acceptance, risk) VALUES (?, ?, ?, ?, ?, ?)',
        (round_code, blueprint_code, title, goal, acceptance, risk),
    )


def list_rounds() -> list[dict]:
    rows = run_query('SELECT * FROM dev_rounds ORDER BY round_code')
    return [dict(r) for r in rows]


def update_round_status(round_code: str, status: str) -> None:
    if status not in ROUND_STATUSES:
        raise ValueError(f'invalid round status: {status}')
    run_execute('UPDATE dev_rounds SET status=?, updated_at=CURRENT_TIMESTAMP WHERE round_code=?', (status, round_code))


def get_round(round_code: str) -> dict | None:
    rows = run_query('SELECT * FROM dev_rounds WHERE round_code=? LIMIT 1', (round_code,))
    return dict(rows[0]) if rows else None


def get_round_progress(round_code: str) -> dict:
    total = run_query('SELECT COUNT(*) cnt FROM dev_tasks WHERE round_code=?', (round_code,))[0]['cnt']
    passed = run_query("SELECT COUNT(*) cnt FROM dev_tasks WHERE round_code=? AND status='passed'", (round_code,))[0]['cnt']
    partial = run_query("SELECT COUNT(*) cnt FROM dev_tasks WHERE round_code=? AND status='partial'", (round_code,))[0]['cnt']
    failed = run_query("SELECT COUNT(*) cnt FROM dev_tasks WHERE round_code=? AND status='failed'", (round_code,))[0]['cnt']
    running = run_query("SELECT COUNT(*) cnt FROM dev_tasks WHERE round_code=? AND status IN ('running','codex_done','verifying')", (round_code,))[0]['cnt']
    return {'round_code': round_code, 'total': total, 'passed': passed, 'partial': partial, 'failed': failed, 'running': running}
