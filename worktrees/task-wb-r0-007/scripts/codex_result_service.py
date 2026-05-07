import json
import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path("runtime/dev_console.db")
WORKTREES_DIR = Path("worktrees")


def _now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _connect():
    return sqlite3.connect(DB_PATH)


def _safe_json_load(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as e:
        return {
            "error": str(e),
            "path": str(path),
        }


def _ensure_table_columns(conn):
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS task_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_code TEXT,
            round_code TEXT,
            status TEXT,
            summary TEXT,
            files_changed TEXT,
            tests_run TEXT,
            test_result TEXT,
            lessons_candidate TEXT,
            error_text TEXT,
            result_path TEXT,
            imported_at TEXT
        )
        """
    )

    cur.execute("PRAGMA table_info(task_results)")
    existing_cols = {row[1] for row in cur.fetchall()}

    required_cols = {
        "task_code": "TEXT",
        "round_code": "TEXT",
        "status": "TEXT",
        "summary": "TEXT",
        "files_changed": "TEXT",
        "tests_run": "TEXT",
        "test_result": "TEXT",
        "lessons_candidate": "TEXT",
        "error_text": "TEXT",
        "result_path": "TEXT",
        "imported_at": "TEXT",
    }

    for col, col_type in required_cols.items():
        if col not in existing_cols:
            cur.execute(f"ALTER TABLE task_results ADD COLUMN {col} {col_type}")

    conn.commit()


def _already_imported(conn, result_path: str):
    cur = conn.cursor()
    cur.execute(
        "SELECT id FROM task_results WHERE result_path = ? LIMIT 1",
        (result_path,),
    )
    return cur.fetchone() is not None


def import_result_file(result_path: Path):
    data = _safe_json_load(result_path)

    if "error" in data:
        print(f"[ERR] invalid json: {result_path} -> {data['error']}")
        return False

    task_code = data.get("task_code", "").strip()
    round_code = data.get("round_code", "").strip()
    status = data.get("status", "codex_done").strip() or "codex_done"
    summary = data.get("summary", "")
    files_changed = json.dumps(data.get("files_changed", []), ensure_ascii=False)
    tests_run = json.dumps(data.get("tests_run", []), ensure_ascii=False)
    test_result = data.get("test_result", "")
    lessons_candidate = json.dumps(data.get("lessons_candidate", []), ensure_ascii=False)
    error_text = data.get("error_text", "")

    if not task_code:
        print(f"[SKIP] missing task_code: {result_path}")
        return False

    if not DB_PATH.exists():
        print(f"[ERR] database not found: {DB_PATH}")
        return False

    conn = _connect()
    try:
        _ensure_table_columns(conn)
        result_path_str = str(result_path)

        if _already_imported(conn, result_path_str):
            print(f"[SKIP] already imported: {result_path}")
            return False

        cur = conn.cursor()

        cur.execute(
            """
            INSERT INTO task_results(
                task_code,
                round_code,
                status,
                summary,
                files_changed,
                tests_run,
                test_result,
                lessons_candidate,
                error_text,
                result_path,
                imported_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                task_code,
                round_code,
                status,
                summary,
                files_changed,
                tests_run,
                test_result,
                lessons_candidate,
                error_text,
                result_path_str,
                _now(),
            ),
        )

        cur.execute(
            """
            UPDATE dev_tasks
            SET status = ?
            WHERE task_code = ?
            """,
            (status, task_code),
        )

        cur.execute(
            """
            UPDATE task_runs
            SET status = ?,
                summary = ?
            WHERE task_code = ?
              AND status = 'running'
            """,
            (status, summary, task_code),
        )

        # runtime log 如果表存在就写入；不存在就跳过，不阻塞主流程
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
                    "codex_result_imported",
                    summary or "codex result imported",
                    json.dumps(data, ensure_ascii=False),
                    _now(),
                ),
            )
        except Exception:
            pass

        _update_runtime_after_result(conn, task_code)
        conn.commit()
        print(f"[IMPORTED] {task_code} <- {result_path}")
        return True

    finally:
        conn.close()


def scan_results():
    if not WORKTREES_DIR.exists():
        print("[INFO] worktrees not found")
        return []

    imported = []
    skipped = []

    for result_path in WORKTREES_DIR.glob("*/result.json"):
        ok = import_result_file(result_path)
        if ok:
            imported.append(str(result_path))
        else:
            skipped.append(str(result_path))

    print(f"[DONE] imported={len(imported)} skipped={len(skipped)}")
    return imported


def _update_runtime_after_result(conn, task_code):
    cur = conn.cursor()

    cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = {row[0] for row in cur.fetchall()}

    if "runtime_state" in tables:
        try:
            cur.execute(
                """
                UPDATE runtime_state
                SET
                    run_status = 'idle',
                    current_action = 'waiting_verification',
                    progress_pct = 30,
                    message = ?
                WHERE id = 1
                """,
                (f"{task_code} result imported",)
            )
            conn.commit()
            print(f"[RUNTIME UPDATED] {task_code}")
        except Exception as e:
            print(f"[RUNTIME UPDATE FAILED] {e}")
        return

    if "runtime_control" in tables:
        try:
            cur.execute(
                """
                UPDATE runtime_control
                SET
                    run_status = 'idle',
                    current_action = 'waiting_verification',
                    progress_pct = 30,
                    message = ?
                WHERE id = 1
                """,
                (f"{task_code} result imported",)
            )
            conn.commit()
            print(f"[RUNTIME CONTROL UPDATED] {task_code}")
        except Exception as e:
            print(f"[RUNTIME CONTROL UPDATE FAILED] {e}")
        return

    print("[RUNTIME UPDATE SKIPPED] no runtime table found")


if __name__ == "__main__":
    scan_results()