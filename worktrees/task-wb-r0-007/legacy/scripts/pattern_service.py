# -*- coding: utf-8 -*-
from __future__ import annotations

import sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "runtime" / "dev_console.db"


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def list_patterns(category_l1: str = "", keyword: str = "") -> pd.DataFrame:
    conn = get_conn()
    try:
        sql = "SELECT * FROM solution_patterns WHERE is_active = 1"
        params = []

        if category_l1:
            sql += " AND category_l1 = ?"
            params.append(category_l1)

        if keyword:
            sql += """
            AND (
                pattern_code LIKE ?
                OR title LIKE ?
                OR problem_pattern LIKE ?
                OR solution_summary LIKE ?
                OR related_tags LIKE ?
            )
            """
            kw = f"%{keyword}%"
            params.extend([kw, kw, kw, kw, kw])

        sql += " ORDER BY updated_at DESC, pattern_code ASC"
        return pd.read_sql_query(sql, conn, params=params)
    finally:
        conn.close()


def get_pattern_by_code(pattern_code: str):
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT * FROM solution_patterns WHERE pattern_code = ?",
            (pattern_code,)
        )
        row = cur.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def list_recent_patterns(limit: int = 5) -> pd.DataFrame:
    conn = get_conn()
    try:
        sql = """
        SELECT pattern_code, title, category_l1, category_l2, updated_at
        FROM solution_patterns
        WHERE is_active = 1
        ORDER BY updated_at DESC, pattern_code ASC
        LIMIT ?
        """
        return pd.read_sql_query(sql, conn, params=[limit])
    finally:
        conn.close()


def add_solution_case(
    case_code: str,
    pattern_code: str,
    task_code: str,
    project_name: str,
    module_name: str,
    problem_snapshot: str,
    fix_actions: str,
    result_summary: str,
    validation_result: str,
    is_success: int = 1,
):
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute("""
        INSERT INTO solution_cases(
            case_code, pattern_code, task_code, project_name, module_name,
            problem_snapshot, fix_actions, result_summary, validation_result, is_success
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            case_code, pattern_code, task_code, project_name, module_name,
            problem_snapshot, fix_actions, result_summary, validation_result, is_success
        ))

        if pattern_code:
            cur.execute("""
            UPDATE solution_patterns
            SET reuse_count = COALESCE(reuse_count, 0) + 1,
                updated_at = CURRENT_TIMESTAMP
            WHERE pattern_code = ?
            """, (pattern_code,))

        conn.commit()
    finally:
        conn.close()