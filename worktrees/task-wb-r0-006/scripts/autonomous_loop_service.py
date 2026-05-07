import time
import sqlite3
from pathlib import Path
from datetime import datetime

from scripts.codex_dispatch_service import dispatch_next_task
from scripts.context_builder_service import build_context
from scripts.result_to_verify_pipeline import run_pipeline

DB_PATH = Path("runtime/dev_console.db")
WORKSPACE_ROOT = Path(".").resolve()


def _now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _connect():
    return sqlite3.connect(DB_PATH)


def _get_active_round():
    if not DB_PATH.exists():
        return None

    conn = _connect()
    try:
        cur = conn.cursor()

        # 优先找 running 状态的 round
        cur.execute(
            """
            SELECT round_code
            FROM dev_rounds
            WHERE status = 'running'
            ORDER BY id DESC
            LIMIT 1
            """
        )
        row = cur.fetchone()

        if row:
            return row[0]

        # 兜底：找 queued / planned 里最近的
        cur.execute(
            """
            SELECT round_code
            FROM dev_rounds
            WHERE status IN ('queued', 'planned')
            ORDER BY id DESC
            LIMIT 1
            """
        )
        row = cur.fetchone()

        return row[0] if row else None

    finally:
        conn.close()


def _get_task_status(task_code):
    conn = _connect()
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT status FROM dev_tasks WHERE task_code = ? LIMIT 1",
            (task_code,),
        )
        row = cur.fetchone()
        return row[0] if row else None
    finally:
        conn.close()


def _get_next_running_without_result():
    conn = _connect()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT t.task_code
            FROM dev_tasks t
            LEFT JOIN task_results r
              ON r.task_code = t.task_code
            WHERE t.status = 'running'
              AND r.id IS NULL
            ORDER BY t.id ASC
            LIMIT 1
            """
        )
        row = cur.fetchone()
        return row[0] if row else None
    finally:
        conn.close()


def _get_result_path(task_code):
    return WORKSPACE_ROOT / "worktrees" / task_code.lower() / "result.json"


def _has_pending_or_queued(round_code):
    conn = _connect()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT COUNT(*)
            FROM dev_tasks
            WHERE round_code = ?
              AND status IN ('pending', 'queued')
            """,
            (round_code,),
        )
        row = cur.fetchone()
        return (row[0] if row else 0) > 0
    finally:
        conn.close()


def _round_summary(round_code):
    conn = _connect()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT status, COUNT(*)
            FROM dev_tasks
            WHERE round_code = ?
            GROUP BY status
            """,
            (round_code,),
        )
        return dict(cur.fetchall())
    finally:
        conn.close()


def _update_runtime(message, action="autonomous_loop", progress=0, run_status="running", task_code=""):
    if not DB_PATH.exists():
        return

    conn = _connect()
    try:
        cur = conn.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = {row[0] for row in cur.fetchall()}

        table = None
        if "runtime_control" in tables:
            table = "runtime_control"
        elif "runtime_state" in tables:
            table = "runtime_state"

        if not table:
            return

        cur.execute(
            f"""
            UPDATE {table}
            SET run_status = ?,
                task_code = ?,
                current_action = ?,
                progress_pct = ?,
                message = ?,
                updated_at = ?
            WHERE id = 1
            """,
            (run_status, task_code, action, progress, message, _now()),
        )

        conn.commit()

    except Exception as e:
        print(f"[WARN] runtime update failed: {e}")

    finally:
        conn.close()


def _append_loop_log(round_code, task_code, message):
    if not DB_PATH.exists():
        return

    conn = _connect()
    try:
        cur = conn.cursor()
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
                    "autonomous_loop",
                    message,
                    "{}",
                    _now(),
                ),
            )
            conn.commit()
        except Exception:
            pass
    finally:
        conn.close()


def run_once(round_code=None):
    round_code = round_code or _get_active_round()

    if not round_code:
        print("[STOP] no active round found")
        return False

    print(f"[ROUND] {round_code}")
    _update_runtime(
        message=f"Autonomous loop running for {round_code}",
        action="autonomous_loop_start",
        progress=5,
        run_status="running",
    )

    # 1. 先处理已经有 result.json 的 running 任务
    running_task = _get_next_running_without_result()

    if running_task:
        result_path = _get_result_path(running_task)

        if result_path.exists():
            print(f"[RESULT FOUND] {running_task}: {result_path}")
            _append_loop_log(round_code, running_task, "result found, running pipeline")
            run_pipeline()
            return True

        print(f"[WAITING RESULT] {running_task}: {result_path}")
        _update_runtime(
            message=f"Waiting result.json for {running_task}",
            action="waiting_result",
            progress=50,
            run_status="running",
            task_code=running_task,
        )
        return False

    # 2. 如果没有 running 任务，分发下一条 queued/pending
    if _has_pending_or_queued(round_code):
        print("[DISPATCH] dispatching next task")
        result = dispatch_next_task(round_code, WORKSPACE_ROOT)

        if not result:
            print("[IDLE] no task dispatched")
            return False

        task_code = result["task_code"]

        print(f"[DISPATCHED] {task_code}")
        _append_loop_log(round_code, task_code, "task dispatched")

        # 3. 生成 CODEX_CONTEXT
        ok = build_context(task_code)

        if ok:
            print(f"[CONTEXT READY] {task_code}")
            _append_loop_log(round_code, task_code, "context built")
            _update_runtime(
                message=f"{task_code} dispatched and context built",
                action="waiting_codex",
                progress=35,
                run_status="running",
                task_code=task_code,
            )
        else:
            print(f"[CONTEXT FAILED] {task_code}")
            _update_runtime(
                message=f"{task_code} context build failed",
                action="context_failed",
                progress=20,
                run_status="running",
                task_code=task_code,
            )

        return True

    # 4. 没有 pending/queued/running，打印 summary
    summary = _round_summary(round_code)
    print("[ROUND SUMMARY]", summary)

    if summary and all(k in ("passed", "partial", "failed") for k in summary.keys()):
        print("[ROUND HAS NO ACTIVE TASKS]")
        _update_runtime(
            message=f"Round {round_code} has no active tasks: {summary}",
            action="round_waiting_review",
            progress=100,
            run_status="idle",
        )
        return False

    print("[IDLE] nothing to do")
    _update_runtime(
        message="Nothing to do",
        action="idle",
        progress=100,
        run_status="idle",
    )
    return False


def run_loop(round_code=None, interval_sec=5, max_cycles=1):
    print("========== AUTONOMOUS LOOP START ==========")
    print(f"workspace_root={WORKSPACE_ROOT}")

    cycles = 0

    while cycles < max_cycles:
        cycles += 1
        print(f"\n--- cycle {cycles}/{max_cycles} ---")
        did_work = run_once(round_code=round_code)

        if cycles < max_cycles:
            time.sleep(interval_sec)

        # V1 默认只做一步，除非用户显式指定 max_cycles > 1
        if not did_work and max_cycles == 1:
            break

    print("========== AUTONOMOUS LOOP END ==========")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--round", dest="round_code", default=None)
    parser.add_argument("--interval", dest="interval_sec", type=int, default=5)
    parser.add_argument("--cycles", dest="max_cycles", type=int, default=1)

    args = parser.parse_args()

    run_loop(
        round_code=args.round_code,
        interval_sec=args.interval_sec,
        max_cycles=args.max_cycles,
    )
