from __future__ import annotations

import json

from scripts.round_service import list_rounds, get_round_progress
from scripts.runtime_state_service import get_runtime_state
from scripts.workbench_db import run_execute, run_query


def get_dashboard_summary() -> dict:
    def cnt(sql: str, params: tuple = ()) -> int:
        rows = run_query(sql, params)
        return int(rows[0]['cnt']) if rows else 0

    return {
        'total_tasks': cnt('SELECT COUNT(*) AS cnt FROM dev_tasks'),
        'pending_tasks': cnt("SELECT COUNT(*) AS cnt FROM dev_tasks WHERE status = 'pending'"),
        'queued_tasks': cnt("SELECT COUNT(*) AS cnt FROM dev_tasks WHERE status = 'queued'"),
        'running_tasks': cnt("SELECT COUNT(*) AS cnt FROM dev_tasks WHERE status = 'running'"),
        'passed_tasks': cnt("SELECT COUNT(*) AS cnt FROM dev_tasks WHERE status = 'passed'"),
        'partial_tasks': cnt("SELECT COUNT(*) AS cnt FROM dev_tasks WHERE status = 'partial'"),
        'failed_tasks': cnt("SELECT COUNT(*) AS cnt FROM dev_tasks WHERE status = 'failed'"),
    }


def build_dashboard_snapshot() -> dict:
    rounds = list_rounds()
    summary = get_dashboard_summary()
    tasks_total = summary['total_tasks']
    tasks_passed = summary['passed_tasks']
    tasks_partial = summary['partial_tasks']
    tasks_failed = summary['failed_tasks']
    blockers = tasks_failed
    quality_score = 0 if tasks_total == 0 else round((tasks_passed + tasks_partial * 0.5) / tasks_total * 100, 1)
    active_round = next((r['round_code'] for r in rounds if r['status'] in ('queued', 'running', 'awaiting_verification')), '')
    round_progress = get_round_progress(active_round) if active_round else {}
    payload = {
        'project_status': 'development' if rounds else 'planning',
        'active_round': active_round,
        'rounds_total': len(rounds),
        'rounds_passed': sum(1 for r in rounds if r['status'] == 'passed'),
        'tasks_total': tasks_total,
        'tasks_passed': tasks_passed,
        'tasks_partial': tasks_partial,
        'tasks_failed': tasks_failed,
        'quality_score': quality_score,
        'blockers': blockers,
        'runtime': get_runtime_state(),
        'round_progress': round_progress,
    }
    run_execute(
        'INSERT INTO dashboard_snapshots(project_status, active_round, rounds_total, rounds_passed, tasks_total, tasks_passed, quality_score, blockers, snapshot_json) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)',
        (payload['project_status'], payload['active_round'], payload['rounds_total'], payload['rounds_passed'], tasks_total, tasks_passed, quality_score, blockers, json.dumps(payload, ensure_ascii=False)),
    )
    return payload
