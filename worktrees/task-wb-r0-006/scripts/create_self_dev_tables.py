from __future__ import annotations

import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "runtime" / "dev_console.db"


def get_conn() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _ensure_column(cur: sqlite3.Cursor, table: str, column: str, ddl: str) -> None:
    cols = {row[1] for row in cur.execute(f'PRAGMA table_info({table})').fetchall()}
    if column not in cols:
        cur.execute(f'ALTER TABLE {table} ADD COLUMN {ddl}')


def ensure_tables() -> None:
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.executescript(
            """
            CREATE TABLE IF NOT EXISTS workbench_state (
                state_key TEXT PRIMARY KEY,
                state_value TEXT NOT NULL,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS runtime_control (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                run_status TEXT NOT NULL DEFAULT 'idle',
                stop_requested INTEGER NOT NULL DEFAULT 0,
                round_code TEXT DEFAULT '',
                task_code TEXT DEFAULT '',
                current_action TEXT DEFAULT '',
                progress_pct REAL NOT NULL DEFAULT 0,
                message TEXT DEFAULT '',
                payload_json TEXT DEFAULT '',
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS runtime_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                level TEXT NOT NULL DEFAULT 'info',
                round_code TEXT DEFAULT '',
                task_code TEXT DEFAULT '',
                action_type TEXT DEFAULT '',
                message TEXT DEFAULT '',
                payload_json TEXT DEFAULT '',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS dev_rounds (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                round_code TEXT UNIQUE NOT NULL,
                blueprint_code TEXT DEFAULT '',
                title TEXT NOT NULL,
                goal TEXT DEFAULT '',
                status TEXT NOT NULL DEFAULT 'planned',
                acceptance TEXT DEFAULT '',
                risk TEXT DEFAULT '',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                completed_at TEXT
            );

            CREATE TABLE IF NOT EXISTS dev_tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_code TEXT UNIQUE NOT NULL,
                round_code TEXT DEFAULT '',
                blueprint_code TEXT DEFAULT '',
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                priority TEXT DEFAULT 'P1',
                status TEXT DEFAULT 'pending',
                agent_type TEXT DEFAULT 'general',
                owner TEXT DEFAULT 'Codex',
                related_files TEXT DEFAULT '',
                tests_to_run TEXT DEFAULT '',
                done_definition TEXT DEFAULT '',
                md_path TEXT DEFAULT '',
                created_by TEXT DEFAULT 'system',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                completed_at TEXT
            );

            CREATE TABLE IF NOT EXISTS round_tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                round_code TEXT NOT NULL,
                task_code TEXT NOT NULL,
                queue_order INTEGER DEFAULT 0,
                depends_on TEXT DEFAULT '',
                is_blocker INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS dev_task_queue (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_code TEXT UNIQUE NOT NULL,
                round_code TEXT DEFAULT '',
                queue_status TEXT NOT NULL DEFAULT 'queued',
                worker_ref TEXT DEFAULT '',
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS task_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_code TEXT NOT NULL,
                run_no INTEGER NOT NULL DEFAULT 1,
                status TEXT NOT NULL DEFAULT 'pending',
                agent_type TEXT DEFAULT 'general',
                worker_ref TEXT DEFAULT '',
                branch_name TEXT DEFAULT '',
                worktree_path TEXT DEFAULT '',
                started_at TEXT,
                finished_at TEXT,
                summary TEXT DEFAULT ''
            );

            CREATE TABLE IF NOT EXISTS task_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_code TEXT NOT NULL,
                run_id INTEGER,
                result_status TEXT NOT NULL DEFAULT 'pending',
                files_changed TEXT DEFAULT '',
                self_check TEXT DEFAULT '',
                error_text TEXT DEFAULT '',
                result_json TEXT DEFAULT '',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS verification_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_code TEXT NOT NULL,
                round_code TEXT DEFAULT '',
                result TEXT NOT NULL DEFAULT 'pending',
                checks_total INTEGER DEFAULT 0,
                checks_passed INTEGER DEFAULT 0,
                summary TEXT DEFAULT '',
                detail_json TEXT DEFAULT '',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS dashboard_snapshots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_status TEXT DEFAULT 'planning',
                active_round TEXT DEFAULT '',
                rounds_total INTEGER DEFAULT 0,
                rounds_passed INTEGER DEFAULT 0,
                tasks_total INTEGER DEFAULT 0,
                tasks_passed INTEGER DEFAULT 0,
                quality_score REAL DEFAULT 0,
                blockers INTEGER DEFAULT 0,
                snapshot_json TEXT DEFAULT '',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            INSERT OR IGNORE INTO runtime_control(id, run_status, stop_requested, progress_pct) VALUES (1, 'idle', 0, 0);
            """
        )
        # migrate older dbs
        _ensure_column(cur, 'dev_tasks', 'md_path', 'md_path TEXT DEFAULT ""')
        _ensure_column(cur, 'dev_tasks', 'created_by', 'created_by TEXT DEFAULT "system"')
        _ensure_column(cur, 'dev_task_queue', 'worker_ref', 'worker_ref TEXT DEFAULT ""')
        conn.commit()
    finally:
        conn.close()


if __name__ == '__main__':
    ensure_tables()
    print('workbench tables ready:', DB_PATH)
