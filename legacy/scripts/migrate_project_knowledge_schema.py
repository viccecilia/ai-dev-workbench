# -*- coding: utf-8 -*-
from __future__ import annotations

import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "runtime" / "dev_console.db"


TARGET_COLUMNS = {
    "project_modules": {
        "module_code": "TEXT",
        "module_name": "TEXT",
        "module_type": "TEXT",
        "file_path": "TEXT",
        "summary": "TEXT",
        "depends_on": "TEXT",
        "used_tables": "TEXT",
        "used_functions": "TEXT",
        "entry_points": "TEXT",
        "risk_notes": "TEXT",
        "module_chain": "TEXT",
        "related_pages": "TEXT",
        "related_apis": "TEXT",
        "created_at": "TEXT",
        "updated_at": "TEXT",
    },
    "project_tables": {
        "table_name": "TEXT",
        "role_summary": "TEXT",
        "key_fields": "TEXT",
        "related_modules": "TEXT",
        "upstream_tables": "TEXT",
        "downstream_tables": "TEXT",
        "current_risks": "TEXT",
        "read_by_modules": "TEXT",
        "write_by_modules": "TEXT",
        "created_at": "TEXT",
        "updated_at": "TEXT",
    },
    "project_flows": {
        "flow_code": "TEXT",
        "flow_name": "TEXT",
        "start_module": "TEXT",
        "steps_summary": "TEXT",
        "related_tables": "TEXT",
        "related_pages": "TEXT",
        "current_status": "TEXT",
        "known_gaps": "TEXT",
        "module_chain": "TEXT",
        "entry_conditions": "TEXT",
        "exit_conditions": "TEXT",
        "trigger_actions": "TEXT",
        "affected_statuses": "TEXT",
        "created_at": "TEXT",
        "updated_at": "TEXT",
    },
    "shared_components": {
        "component_code": "TEXT",
        "component_name": "TEXT",
        "component_type": "TEXT",
        "summary": "TEXT",
        "owner_module": "TEXT",
        "used_by_modules": "TEXT",
        "input_contract": "TEXT",
        "output_contract": "TEXT",
        "do_not_duplicate": "INTEGER",
        "reuse_rules": "TEXT",
        "migration_notes": "TEXT",
        "dependency_modules": "TEXT",
        "related_tables": "TEXT",
        "created_at": "TEXT",
        "updated_at": "TEXT",
    },
}


CREATE_SQL = {
    "project_modules": """
    CREATE TABLE IF NOT EXISTS project_modules (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        module_code TEXT UNIQUE,
        module_name TEXT,
        module_type TEXT,
        file_path TEXT,
        summary TEXT,
        depends_on TEXT,
        used_tables TEXT,
        used_functions TEXT,
        entry_points TEXT,
        risk_notes TEXT,
        module_chain TEXT,
        related_pages TEXT,
        related_apis TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    """,
    "project_tables": """
    CREATE TABLE IF NOT EXISTS project_tables (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        table_name TEXT UNIQUE,
        role_summary TEXT,
        key_fields TEXT,
        related_modules TEXT,
        upstream_tables TEXT,
        downstream_tables TEXT,
        current_risks TEXT,
        read_by_modules TEXT,
        write_by_modules TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    """,
    "project_flows": """
    CREATE TABLE IF NOT EXISTS project_flows (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        flow_code TEXT UNIQUE,
        flow_name TEXT,
        start_module TEXT,
        steps_summary TEXT,
        related_tables TEXT,
        related_pages TEXT,
        current_status TEXT,
        known_gaps TEXT,
        module_chain TEXT,
        entry_conditions TEXT,
        exit_conditions TEXT,
        trigger_actions TEXT,
        affected_statuses TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    """,
    "shared_components": """
    CREATE TABLE IF NOT EXISTS shared_components (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        component_code TEXT UNIQUE,
        component_name TEXT,
        component_type TEXT,
        summary TEXT,
        owner_module TEXT,
        used_by_modules TEXT,
        input_contract TEXT,
        output_contract TEXT,
        do_not_duplicate INTEGER DEFAULT 1,
        reuse_rules TEXT,
        migration_notes TEXT,
        dependency_modules TEXT,
        related_tables TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    """,
}


def ensure_table(cur: sqlite3.Cursor, table_name: str) -> None:
    cur.execute(CREATE_SQL[table_name])


def get_columns(cur: sqlite3.Cursor, table_name: str) -> set[str]:
    cur.execute(f"PRAGMA table_info({table_name})")
    rows = cur.fetchall()
    return {row[1] for row in rows}


def ensure_columns(cur: sqlite3.Cursor, table_name: str) -> None:
    existing = get_columns(cur, table_name)
    for col_name, col_type in TARGET_COLUMNS[table_name].items():
        if col_name not in existing:
            cur.execute(f"ALTER TABLE {table_name} ADD COLUMN {col_name} {col_type}")


def main() -> None:
    conn = sqlite3.connect(DB_PATH)
    try:
        cur = conn.cursor()
        for table_name in TARGET_COLUMNS.keys():
            ensure_table(cur, table_name)
            ensure_columns(cur, table_name)
        conn.commit()
    finally:
        conn.close()

    print("项目底稿表结构迁移完成。")


if __name__ == "__main__":
    main()