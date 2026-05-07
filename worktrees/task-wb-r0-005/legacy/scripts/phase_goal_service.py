
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "runtime" / "dev_console.db"


def _conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def ensure_phase_tables() -> None:
    conn = _conn()
    try:
        cur = conn.cursor()
        cur.execute("""
        CREATE TABLE IF NOT EXISTS phase_goals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            phase_code TEXT NOT NULL UNIQUE,
            phase_name TEXT NOT NULL,
            goal_summary TEXT NOT NULL,
            done_definition TEXT NOT NULL,
            priority TEXT DEFAULT 'P0',
            status TEXT NOT NULL DEFAULT 'planned',
            current_task_code TEXT,
            auto_mode TEXT NOT NULL DEFAULT 'semi_auto',
            allowed_paths TEXT,
            forbidden_paths TEXT,
            max_rounds INTEGER NOT NULL DEFAULT 2,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """)
        cur.execute("""
        CREATE TABLE IF NOT EXISTS phase_goal_tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            phase_code TEXT NOT NULL,
            task_code TEXT NOT NULL,
            sequence_no INTEGER NOT NULL DEFAULT 0,
            dependency_tasks TEXT,
            auto_mode TEXT DEFAULT 'semi_auto',
            status TEXT NOT NULL DEFAULT 'pending',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(phase_code, task_code)
        )
        """)
        cur.execute("""
        CREATE TABLE IF NOT EXISTS phase_execution_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            phase_code TEXT NOT NULL,
            task_code TEXT,
            round_no INTEGER DEFAULT 0,
            action_type TEXT NOT NULL,
            result_summary TEXT,
            payload_json TEXT,
            is_success INTEGER DEFAULT 0,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """)
        cur.execute("""
        CREATE TABLE IF NOT EXISTS phase_reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            phase_code TEXT NOT NULL,
            review_summary TEXT NOT NULL,
            pass_flag INTEGER NOT NULL DEFAULT 0,
            remaining_gaps TEXT,
            next_phase_code TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """)
        conn.commit()
    finally:
        conn.close()


def create_phase_goal(
    phase_code: str,
    phase_name: str,
    goal_summary: str,
    done_definition: str,
    priority: str = "P0",
    auto_mode: str = "semi_auto",
    allowed_paths: list[str] | None = None,
    forbidden_paths: list[str] | None = None,
    max_rounds: int = 2,
) -> int:
    conn = _conn()
    try:
        cur = conn.cursor()
        cur.execute("""
        INSERT INTO phase_goals(
            phase_code, phase_name, goal_summary, done_definition, priority,
            auto_mode, allowed_paths, forbidden_paths, max_rounds
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            phase_code,
            phase_name,
            goal_summary,
            done_definition,
            priority,
            auto_mode,
            json.dumps(allowed_paths or [], ensure_ascii=False),
            json.dumps(forbidden_paths or [], ensure_ascii=False),
            max_rounds,
        ))
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def list_phases() -> list[dict]:
    conn = _conn()
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM phase_goals ORDER BY id ASC")
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()


def get_phase(phase_code: str) -> dict | None:
    conn = _conn()
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM phase_goals WHERE phase_code = ?", (phase_code,))
        row = cur.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def update_phase_status(phase_code: str, status: str, current_task_code: str = "") -> None:
    conn = _conn()
    try:
        cur = conn.cursor()
        cur.execute("""
        UPDATE phase_goals
        SET status = ?, current_task_code = ?, updated_at = CURRENT_TIMESTAMP
        WHERE phase_code = ?
        """, (status, current_task_code or None, phase_code))
        conn.commit()
    finally:
        conn.close()


def add_phase_task(
    phase_code: str,
    task_code: str,
    sequence_no: int,
    dependency_tasks: list[str] | None = None,
    auto_mode: str = "semi_auto",
    status: str = "pending",
) -> None:
    conn = _conn()
    try:
        cur = conn.cursor()
        cur.execute("""
        INSERT INTO phase_goal_tasks(
            phase_code, task_code, sequence_no, dependency_tasks, auto_mode, status
        ) VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(phase_code, task_code) DO UPDATE SET
            sequence_no = excluded.sequence_no,
            dependency_tasks = excluded.dependency_tasks,
            auto_mode = excluded.auto_mode,
            status = excluded.status,
            updated_at = CURRENT_TIMESTAMP
        """, (
            phase_code,
            task_code,
            sequence_no,
            json.dumps(dependency_tasks or [], ensure_ascii=False),
            auto_mode,
            status,
        ))
        conn.commit()
    finally:
        conn.close()


def list_phase_tasks(phase_code: str) -> list[dict]:
    conn = _conn()
    try:
        cur = conn.cursor()
        cur.execute("""
        SELECT * FROM phase_goal_tasks
        WHERE phase_code = ?
        ORDER BY sequence_no ASC, id ASC
        """, (phase_code,))
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()


def update_phase_task_status(phase_code: str, task_code: str, status: str) -> None:
    conn = _conn()
    try:
        cur = conn.cursor()
        cur.execute("""
        UPDATE phase_goal_tasks
        SET status = ?, updated_at = CURRENT_TIMESTAMP
        WHERE phase_code = ? AND task_code = ?
        """, (status, phase_code, task_code))
        conn.commit()
    finally:
        conn.close()


def add_phase_execution_log(
    phase_code: str,
    action_type: str,
    task_code: str = "",
    round_no: int = 0,
    result_summary: str = "",
    payload_json: dict | None = None,
    is_success: bool = False,
) -> int:
    conn = _conn()
    try:
        cur = conn.cursor()
        cur.execute("""
        INSERT INTO phase_execution_logs(
            phase_code, task_code, round_no, action_type, result_summary, payload_json, is_success
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            phase_code,
            task_code or None,
            round_no,
            action_type,
            result_summary,
            json.dumps(payload_json or {}, ensure_ascii=False),
            1 if is_success else 0,
        ))
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def add_phase_review(
    phase_code: str,
    review_summary: str,
    pass_flag: bool,
    remaining_gaps: str = "",
    next_phase_code: str = "",
) -> int:
    conn = _conn()
    try:
        cur = conn.cursor()
        cur.execute("""
        INSERT INTO phase_reviews(
            phase_code, review_summary, pass_flag, remaining_gaps, next_phase_code
        ) VALUES (?, ?, ?, ?, ?)
        """, (
            phase_code,
            review_summary,
            1 if pass_flag else 0,
            remaining_gaps,
            next_phase_code or None,
        ))
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()
