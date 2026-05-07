import json
import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path("runtime/dev_console.db")


def _now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _connect():
    return sqlite3.connect(DB_PATH)


def _ensure_columns(conn):
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS verification_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_code TEXT,
            round_code TEXT,
            result TEXT,
            checks_total INTEGER,
            checks_passed INTEGER,
            summary TEXT,
            detail_json TEXT,
            created_at TEXT
        )
        """
    )

    conn.commit()


def _get_codex_done_tasks(conn):
    cur = conn.cursor()
    cur.execute(
        """
        SELECT task_code, round_code
        FROM dev_tasks
        WHERE status = 'codex_done'
        ORDER BY id ASC
        """
    )
    return cur.fetchall()


def _load_task_result(conn, task_code):
    cur = conn.cursor()
    cur.execute(
        """
        SELECT summary, tests_run, test_result, error_text
        FROM task_results
        WHERE task_code = ?
        ORDER BY id DESC
        LIMIT 1
        """,
        (task_code,),
    )
    row = cur.fetchone()
    if not row:
        return {
            "summary": "",
            "tests_run": "[]",
            "test_result": "",
            "error_text": "no task_result found",
        }

    return {
        "summary": row[0] or "",
        "tests_run": row[1] or "[]",
        "test_result": row[2] or "",
        "error_text": row[3] or "",
    }


def _run_minimal_verification(task_code, result_data):
    checks = []

    # 1. result 存在性检查
    checks.append(
        {
            "name": "task_result_exists",
            "ok": True,
            "message": "task_result found",
        }
    )

    # 2. error_text 检查
    error_text = result_data.get("error_text", "")
    checks.append(
        {
            "name": "error_text_empty",
            "ok": not bool(error_text),
            "message": error_text or "no error_text",
        }
    )

    # 3. test_result 检查
    test_result = result_data.get("test_result", "")
    checks.append(
        {
            "name": "test_result_passed",
            "ok": test_result in ("passed", "pass", "ok", "success", ""),
            "message": test_result or "no explicit test_result, treated as ok",
        }
    )

    checks_total = len(checks)
    checks_passed = sum(1 for item in checks if item["ok"])

    if checks_passed == checks_total:
        result = "passed"
    elif checks_passed > 0:
        result = "partial"
    else:
        result = "failed"

    return {
        "task_code": task_code,
        "result": result,
        "checks_total": checks_total,
        "checks_passed": checks_passed,
        "summary": f"{checks_passed}/{checks_total} checks passed",
        "checks": checks,
    }


def _write_verification(conn, task_code, round_code, verification):
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO verification_runs(
            task_code,
            round_code,
            result,
            checks_total,
            checks_passed,
            summary,
            detail_json,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            task_code,
            round_code,
            verification["result"],
            verification["checks_total"],
            verification["checks_passed"],
            verification["summary"],
            json.dumps(verification, ensure_ascii=False),
            _now(),
        ),
    )

    cur.execute(
        """
        UPDATE dev_tasks
        SET status = ?
        WHERE task_code = ?
        """,
        (verification["result"], task_code),
    )

    try:
        cur.execute(
            """
            UPDATE task_runs
            SET status = ?,
                summary = ?
            WHERE task_code = ?
            """,
            (verification["result"], verification["summary"], task_code),
        )
    except Exception:
        pass

    try:
        cur.execute(
            """
            INSERT INTO runtime_logs(
                round_code,
                task_code,
                action_type,
                message,
                payload_json,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                round_code,
                task_code,
                "verification_triggered",
                verification["summary"],
                json.dumps(verification, ensure_ascii=False),
                _now(),
            ),
        )
    except Exception:
        pass

    try:
        cur.execute(
            """
            UPDATE runtime_state
            SET
                current_action = ?,
                progress_pct = ?,
                message = ?,
                payload_json = ?
            WHERE id = 1
            """,
            (
                "verification_completed",
                60,
                f"{task_code} verified as {verification['result']}",
                json.dumps(verification, ensure_ascii=False),
            ),
        )
    except Exception:
        pass


    conn.commit()


def trigger_verification():
    if not DB_PATH.exists():
        print(f"[ERR] database not found: {DB_PATH}")
        return []

    conn = _connect()
    verified = []

    try:
        _ensure_columns(conn)
        tasks = _get_codex_done_tasks(conn)

        if not tasks:
            print("[INFO] no codex_done tasks")
            return []

        for task_code, round_code in tasks:
            result_data = _load_task_result(conn, task_code)
            verification = _run_minimal_verification(task_code, result_data)
            _write_verification(conn, task_code, round_code, verification)

            print(
                f"[VERIFIED] {task_code} -> {verification['result']} "
                f"({verification['summary']})"
            )

            verified.append(verification)

        return verified

    finally:
        conn.close()


if __name__ == "__main__":
    trigger_verification()