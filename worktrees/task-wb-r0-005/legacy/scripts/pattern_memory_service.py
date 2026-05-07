from __future__ import annotations

import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "runtime" / "dev_console.db"


def save_solution_case(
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
) -> None:
    conn = sqlite3.connect(DB_PATH)
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO solution_cases(
                case_code, pattern_code, task_code, project_name, module_name,
                problem_snapshot, fix_actions, result_summary, validation_result, is_success
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                case_code,
                pattern_code,
                task_code,
                project_name,
                module_name,
                problem_snapshot,
                fix_actions,
                result_summary,
                validation_result,
                is_success,
            ),
        )
        if pattern_code:
            cur.execute(
                """
                UPDATE solution_patterns
                SET reuse_count = COALESCE(reuse_count, 0) + 1,
                    updated_at = CURRENT_TIMESTAMP
                WHERE pattern_code = ?
                """,
                (pattern_code,),
            )
        conn.commit()
    finally:
        conn.close()
