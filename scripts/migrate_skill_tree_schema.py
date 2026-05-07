# scripts/migrate_skill_tree_schema.py
# -*- coding: utf-8 -*-

from __future__ import annotations

import sqlite3
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "runtime" / "dev_console.db"


COLUMNS = {
    "skill_tree_path": "TEXT",
    "skill_level": "TEXT DEFAULT 'leaf'",
    "parent_skill": "TEXT",
    "inject_scope": "TEXT DEFAULT 'codex_context'",
    "task_tags": "TEXT",
    "priority": "INTEGER DEFAULT 50",
}


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def column_exists(conn: sqlite3.Connection, table: str, column: str) -> bool:
    cur = conn.cursor()
    cur.execute(f"PRAGMA table_info({table})")
    return any(row["name"] == column for row in cur.fetchall())


def add_column_if_missing(conn: sqlite3.Connection, table: str, column: str, definition: str) -> None:
    if column_exists(conn, table, column):
        print(f"[SKIP] column exists: {column}")
        return

    sql = f"ALTER TABLE {table} ADD COLUMN {column} {definition}"
    conn.execute(sql)
    conn.commit()
    print(f"[OK] added column: {column}")


def main() -> None:
    print("========== MIGRATE SKILL TREE SCHEMA ==========")
    print(f"DB_PATH = {DB_PATH}")

    with get_conn() as conn:
        for column, definition in COLUMNS.items():
            add_column_if_missing(
                conn,
                "external_agent_skills",
                column,
                definition,
            )

    print("========== DONE ==========")


if __name__ == "__main__":
    main()