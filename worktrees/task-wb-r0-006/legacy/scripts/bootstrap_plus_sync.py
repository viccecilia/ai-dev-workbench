# -*- coding: utf-8 -*-
from __future__ import annotations

import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "runtime" / "dev_console.db"

DDL = [
    """
    CREATE TABLE IF NOT EXISTS analysis_jobs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        job_type TEXT NOT NULL,
        job_title TEXT NOT NULL,
        trigger_source TEXT,
        related_task TEXT,
        priority TEXT DEFAULT 'P1',
        requires_plus INTEGER NOT NULL DEFAULT 0,
        status TEXT NOT NULL DEFAULT 'pending',
        upload_manifest TEXT,
        inbox_batch_name TEXT,
        sync_summary TEXT,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        updated_at TEXT
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS project_modules (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        module_code TEXT UNIQUE,
        module_name TEXT NOT NULL,
        module_type TEXT,
        file_path TEXT,
        summary TEXT,
        depends_on TEXT,
        used_tables TEXT,
        used_functions TEXT,
        entry_points TEXT,
        risk_notes TEXT,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS project_tables (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        table_name TEXT UNIQUE,
        role_summary TEXT,
        key_fields TEXT,
        related_modules TEXT,
        upstream_tables TEXT,
        downstream_tables TEXT,
        current_risks TEXT,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS project_flows (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        flow_code TEXT UNIQUE,
        flow_name TEXT NOT NULL,
        start_module TEXT,
        steps_summary TEXT,
        related_tables TEXT,
        related_pages TEXT,
        current_status TEXT,
        known_gaps TEXT,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS shared_components (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        component_code TEXT UNIQUE,
        component_name TEXT NOT NULL,
        component_type TEXT,
        summary TEXT,
        owner_module TEXT,
        used_by_modules TEXT,
        input_contract TEXT,
        output_contract TEXT,
        do_not_duplicate INTEGER NOT NULL DEFAULT 1,
        reuse_rules TEXT,
        migration_notes TEXT,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS project_sync_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        batch_name TEXT,
        sql_files TEXT,
        md_files TEXT,
        imported_tables TEXT,
        summary TEXT,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )
    """,
]

def ensure_dirs() -> None:
    for rel in ["plus_sync/inbox", "plus_sync/archive", "docs/project_map"]:
        (ROOT / rel).mkdir(parents=True, exist_ok=True)

def main() -> None:
    ensure_dirs()
    conn = sqlite3.connect(DB_PATH)
    try:
        cur = conn.cursor()
        for ddl in DDL:
            cur.execute(ddl)
        conn.commit()
    finally:
        conn.close()
    print("Plus Sync 基础表和目录已创建完成。")

if __name__ == "__main__":
    main()
