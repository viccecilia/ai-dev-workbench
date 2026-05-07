import sqlite3
from pathlib import Path
from datetime import datetime

from scripts.codex_result_service import scan_results
from scripts.verification_trigger_service import trigger_verification

DB_PATH = Path("runtime/dev_console.db")


def _now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _connect():
    return sqlite3.connect(DB_PATH)


def update_runtime_pipeline_status(
    run_status,
    current_action,
    progress_pct,
    message
):
    if not DB_PATH.exists():
        print("[WARN] dev_console.db not found")
        return

    conn = _connect()

    try:
        cur = conn.cursor()

        cur.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type='table'
            """
        )

        tables = {row[0] for row in cur.fetchall()}

        target_table = None

        if "runtime_control" in tables:
            target_table = "runtime_control"

        elif "runtime_state" in tables:
            target_table = "runtime_state"

        if not target_table:
            print("[WARN] no runtime table found")
            return

        cur.execute(
            f"""
            UPDATE {target_table}
            SET
                run_status = ?,
                current_action = ?,
                progress_pct = ?,
                message = ?,
                updated_at = ?
            WHERE id = 1
            """,
            (
                run_status,
                current_action,
                progress_pct,
                message,
                _now()
            )
        )

        conn.commit()

        print(
            f"[RUNTIME PIPELINE UPDATED] "
            f"{current_action}"
        )

    except Exception as e:
        print(f"[PIPELINE RUNTIME ERROR] {e}")

    finally:
        conn.close()


def run_pipeline():
    print("\n========== RESULT PIPELINE START ==========\n")

    update_runtime_pipeline_status(
        run_status="running",
        current_action="scanning_results",
        progress_pct=20,
        message="Scanning codex results..."
    )

    imported = scan_results()

    update_runtime_pipeline_status(
        run_status="running",
        current_action="verification",
        progress_pct=60,
        message="Running verification..."
    )

    verified = trigger_verification()

    update_runtime_pipeline_status(
        run_status="idle",
        current_action="waiting_next_task",
        progress_pct=100,
        message="Pipeline completed."
    )

    print("\n========== PIPELINE SUMMARY ==========\n")

    print(f"Imported Results: {len(imported)}")
    print(f"Verified Tasks: {len(verified)}")

    print("\n========== RESULT PIPELINE END ==========\n")


if __name__ == "__main__":
    run_pipeline()