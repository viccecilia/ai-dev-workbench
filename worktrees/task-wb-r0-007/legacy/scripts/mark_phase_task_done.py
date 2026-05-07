# -*- coding: utf-8 -*-
from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "runtime" / "dev_console.db"


def list_tables(conn: sqlite3.Connection) -> list[str]:
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    return [str(r[0]) for r in cur.fetchall()]


def table_columns(conn: sqlite3.Connection, table_name: str) -> list[str]:
    cur = conn.cursor()
    cur.execute(f"PRAGMA table_info({table_name})")
    return [str(r[1]) for r in cur.fetchall()]


def update_task_status(conn: sqlite3.Connection, task_code: str, status: str) -> dict:
    candidate_tables = ["phase_goal_tasks", "dev_tasks", "tasks"]
    updated = []

    for table in candidate_tables:
        try:
            cols = set(table_columns(conn, table))
        except Exception:
            continue

        if "task_code" not in cols or "status" not in cols:
            continue

        cur = conn.cursor()
        cur.execute(
            f"UPDATE {table} SET status=? WHERE task_code=?",
            (status, task_code),
        )
        if cur.rowcount:
            updated.append({"table": table, "rows": cur.rowcount})

    conn.commit()
    return {"updated": updated}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--task-code", required=True, help="例如 TASK-R3-001")
    parser.add_argument("--status", default="done", help="默认 done")
    parser.add_argument("--list-tables", action="store_true", help="打印表名")
    args = parser.parse_args()

    conn = sqlite3.connect(DB_PATH)
    try:
        if args.list_tables:
            print("TABLES =", list_tables(conn))

        result = update_task_status(conn, args.task_code, args.status)
        print("DB_PATH =", DB_PATH)
        print("RESULT =", result)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
