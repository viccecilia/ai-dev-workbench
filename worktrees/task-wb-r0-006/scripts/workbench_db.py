from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable, Sequence

BASE_DIR = Path(__file__).resolve().parent.parent
DB_DIR = BASE_DIR / "runtime"
DB_PATH = DB_DIR / "dev_console.db"


def get_conn() -> sqlite3.Connection:
    DB_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def run_query(sql: str, params: Sequence | tuple = ()) -> list[sqlite3.Row]:
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute(sql, tuple(params))
        return cur.fetchall()
    finally:
        conn.close()


def run_execute(sql: str, params: Sequence | tuple = ()) -> int:
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute(sql, tuple(params))
        conn.commit()
        return int(cur.lastrowid or 0)
    finally:
        conn.close()


def run_many(sql: str, rows: Iterable[Sequence]) -> None:
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.executemany(sql, list(rows))
        conn.commit()
    finally:
        conn.close()
