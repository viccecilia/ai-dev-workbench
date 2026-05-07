from __future__ import annotations

import re
import sqlite3
from pathlib import Path
from typing import Any

from scripts.create_self_dev_tables import ensure_self_dev_tables

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / 'runtime' / 'dev_console.db'


def _conn() -> sqlite3.Connection:
    ensure_self_dev_tables()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def list_recent_incidents(limit: int = 20) -> list[dict[str, Any]]:
    conn = _conn()
    try:
        rows = conn.execute(
            """
            SELECT incident_code, source_type, module_name, file_path, symptom_summary,
                   chosen_pattern_code, resolution_status, updated_at
            FROM incident_logs
            ORDER BY updated_at DESC, id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def list_recent_pdca(limit: int = 10) -> list[dict[str, Any]]:
    conn = _conn()
    try:
        rows = conn.execute(
            """
            SELECT cycle_code, source_scope, phase_code, task_code, result_summary, updated_at
            FROM pdca_cycles
            ORDER BY updated_at DESC, id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def list_self_improvements(status: str = 'open', limit: int = 20) -> list[dict[str, Any]]:
    conn = _conn()
    try:
        if status == 'all':
            rows = conn.execute(
                """
                SELECT improvement_code, title, improvement_type, target_file, expected_gain, status, updated_at
                FROM workbench_self_improvements
                ORDER BY updated_at DESC, id DESC LIMIT ?
                """,
                (limit,),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT improvement_code, title, improvement_type, target_file, expected_gain, status, updated_at
                FROM workbench_self_improvements
                WHERE status = ?
                ORDER BY updated_at DESC, id DESC LIMIT ?
                """,
                (status, limit),
            ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def _tokens(text: str) -> list[str]:
    return [t.lower() for t in re.findall(r'[A-Za-z_][A-Za-z0-9_\-]{2,}', text or '')]


def recommend_patterns(error_text: str = '', module_name: str = '', limit: int = 5) -> list[dict[str, Any]]:
    conn = _conn()
    try:
        rows = conn.execute(
            """
            SELECT pattern_code, title, category_l1, category_l2,
                   problem_pattern, solution_summary, related_tags,
                   success_rate, reuse_count, updated_at
            FROM solution_patterns
            WHERE is_active = 1
            ORDER BY success_rate DESC, reuse_count DESC, updated_at DESC
            """
        ).fetchall()
        candidates: list[dict[str, Any]] = []
        tokens = set(_tokens(error_text) + _tokens(module_name))
        for row in rows:
            item = dict(row)
            haystack = ' '.join(
                [
                    item.get('title') or '',
                    item.get('problem_pattern') or '',
                    item.get('solution_summary') or '',
                    item.get('related_tags') or '',
                    item.get('category_l1') or '',
                    item.get('category_l2') or '',
                ]
            ).lower()
            score = 0.0
            for token in tokens:
                if token and token in haystack:
                    score += 1.0
            score += float(item.get('success_rate') or 0) * 2
            score += min(int(item.get('reuse_count') or 0), 5) * 0.2
            if score > 0:
                item['score'] = round(score, 2)
                candidates.append(item)

        rule_rows = conn.execute(
            """
            SELECT problem_keyword, module_keyword, preferred_pattern_code, confidence_score, notes
            FROM recommendation_rules WHERE is_active = 1
            ORDER BY confidence_score DESC, updated_at DESC
            """
        ).fetchall()
        for rule in rule_rows:
            problem_keyword = (rule['problem_keyword'] or '').lower()
            module_keyword = (rule['module_keyword'] or '').lower()
            if (not problem_keyword or problem_keyword in (error_text or '').lower()) and (
                not module_keyword or module_keyword in (module_name or '').lower()
            ):
                for item in candidates:
                    if item['pattern_code'] == rule['preferred_pattern_code']:
                        item['score'] += float(rule['confidence_score'] or 0)
                        item['rule_notes'] = rule['notes']

        candidates.sort(key=lambda x: (-x['score'], -(x.get('success_rate') or 0), -(x.get('reuse_count') or 0)))
        return candidates[:limit]
    finally:
        conn.close()


def save_incident(
    incident_code: str,
    symptom_summary: str,
    error_text: str = '',
    source_type: str = 'project',
    project_name: str = '',
    module_name: str = '',
    file_path: str = '',
    chosen_pattern_code: str = '',
    chosen_solution_code: str = '',
    root_cause_summary: str = '',
    resolution_summary: str = '',
    resolution_status: str = 'open',
) -> None:
    conn = _conn()
    try:
        conn.execute(
            """
            INSERT INTO incident_logs(
                incident_code, source_type, project_name, module_name, file_path,
                error_text, symptom_summary, root_cause_summary,
                chosen_pattern_code, chosen_solution_code, resolution_summary, resolution_status,
                created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
            ON CONFLICT(incident_code) DO UPDATE SET
                source_type=excluded.source_type,
                project_name=excluded.project_name,
                module_name=excluded.module_name,
                file_path=excluded.file_path,
                error_text=excluded.error_text,
                symptom_summary=excluded.symptom_summary,
                root_cause_summary=excluded.root_cause_summary,
                chosen_pattern_code=excluded.chosen_pattern_code,
                chosen_solution_code=excluded.chosen_solution_code,
                resolution_summary=excluded.resolution_summary,
                resolution_status=excluded.resolution_status,
                updated_at=CURRENT_TIMESTAMP
            """,
            (
                incident_code, source_type, project_name, module_name, file_path,
                error_text, symptom_summary, root_cause_summary,
                chosen_pattern_code, chosen_solution_code, resolution_summary, resolution_status,
            ),
        )
        conn.commit()
    finally:
        conn.close()


def save_pdca_cycle(
    cycle_code: str,
    source_scope: str = 'project',
    phase_code: str = '',
    task_code: str = '',
    plan_text: str = '',
    do_text: str = '',
    check_text: str = '',
    act_text: str = '',
    result_summary: str = '',
) -> None:
    conn = _conn()
    try:
        conn.execute(
            """
            INSERT INTO pdca_cycles(
                cycle_code, source_scope, phase_code, task_code,
                plan_text, do_text, check_text, act_text, result_summary,
                created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
            ON CONFLICT(cycle_code) DO UPDATE SET
                source_scope=excluded.source_scope,
                phase_code=excluded.phase_code,
                task_code=excluded.task_code,
                plan_text=excluded.plan_text,
                do_text=excluded.do_text,
                check_text=excluded.check_text,
                act_text=excluded.act_text,
                result_summary=excluded.result_summary,
                updated_at=CURRENT_TIMESTAMP
            """,
            (cycle_code, source_scope, phase_code, task_code, plan_text, do_text, check_text, act_text, result_summary),
        )
        conn.commit()
    finally:
        conn.close()


def save_self_improvement(
    improvement_code: str,
    title: str,
    description: str = '',
    source_incident_code: str = '',
    improvement_type: str = '',
    target_file: str = '',
    expected_gain: str = '',
    status: str = 'open',
) -> None:
    conn = _conn()
    try:
        conn.execute(
            """
            INSERT INTO workbench_self_improvements(
                improvement_code, source_incident_code, title, description,
                improvement_type, target_file, expected_gain, status,
                created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
            ON CONFLICT(improvement_code) DO UPDATE SET
                source_incident_code=excluded.source_incident_code,
                title=excluded.title,
                description=excluded.description,
                improvement_type=excluded.improvement_type,
                target_file=excluded.target_file,
                expected_gain=excluded.expected_gain,
                status=excluded.status,
                updated_at=CURRENT_TIMESTAMP
            """,
            (improvement_code, source_incident_code, title, description, improvement_type, target_file, expected_gain, status),
        )
        conn.commit()
    finally:
        conn.close()
