# -*- coding: utf-8 -*-
from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
RUNTIME_DIR = ROOT / "runtime"
DB_PATH = RUNTIME_DIR / "dev_console.db"
OVERRIDE_PATH = RUNTIME_DIR / "active_phase_override.json"


def ensure_runtime_dir() -> None:
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)


def load_phase_override() -> str | None:
    try:
        if OVERRIDE_PATH.exists():
            data = json.loads(OVERRIDE_PATH.read_text(encoding="utf-8"))
            value = str(data.get("phase_code") or "").strip()
            return value or None
    except Exception:
        return None
    return None


def save_phase_override(phase_code: str) -> None:
    ensure_runtime_dir()
    OVERRIDE_PATH.write_text(
        json.dumps({"phase_code": phase_code}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def _list_tables(conn: sqlite3.Connection) -> list[str]:
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    return [str(r[0]) for r in cur.fetchall()]


def _columns(conn: sqlite3.Connection, table: str) -> list[str]:
    cur = conn.cursor()
    cur.execute(f'PRAGMA table_info("{table}")')
    return [str(r[1]) for r in cur.fetchall()]


def _try_update_table(conn: sqlite3.Connection, table: str, phase_code: str) -> int:
    cols = set(_columns(conn, table))
    if "phase_code" not in cols:
        return 0

    cur = conn.cursor()
    changed = 0

    if "is_active" in cols:
        try:
            cur.execute(f'UPDATE "{table}" SET "is_active"=0 WHERE "is_active" IS NOT NULL')
            cur.execute(f'UPDATE "{table}" SET "is_active"=1 WHERE "phase_code"=?', (phase_code,))
            changed += cur.rowcount or 0
        except Exception:
            pass

    for status_col in ["status", "current_status"]:
        if status_col in cols:
            try:
                cur.execute(
                    f'UPDATE "{table}" SET "{status_col}"="inactive" WHERE "{status_col}" IN ("active","current","running")'
                )
                cur.execute(
                    f'UPDATE "{table}" SET "{status_col}"="active" WHERE "phase_code"=?',
                    (phase_code,),
                )
                changed += cur.rowcount or 0
            except Exception:
                pass

    if "phase_value" in cols and table.lower() in {"runtime_kv", "settings", "app_state"}:
        for key_col in ["key", "name", "setting_key"]:
            if key_col in cols:
                try:
                    cur.execute(
                        f'UPDATE "{table}" SET "phase_value"=? WHERE "{key_col}" IN ("active_phase","current_phase")',
                        (phase_code,),
                    )
                    changed += cur.rowcount or 0
                except Exception:
                    pass

    return changed


def try_set_db_active_phase(phase_code: str) -> dict[str, Any]:
    ensure_runtime_dir()
    if not DB_PATH.exists():
        save_phase_override(phase_code)
        return {
            "ok": False,
            "reason": "db_not_found",
            "override_written": True,
            "db_path": str(DB_PATH),
            "updated_tables": [],
        }

    updated_tables: list[str] = []
    conn = sqlite3.connect(DB_PATH)
    try:
        tables = _list_tables(conn)
        for table in tables:
            if "phase" not in table.lower():
                continue
            changed = _try_update_table(conn, table, phase_code)
            if changed:
                updated_tables.append(table)
        conn.commit()
    finally:
        conn.close()

    save_phase_override(phase_code)
    return {
        "ok": True,
        "override_written": True,
        "db_path": str(DB_PATH),
        "updated_tables": updated_tables,
        "phase_code": phase_code,
    }


def resolve_phase_code(cli_phase_code: str | None, default: str = "PHASE-P0") -> str:
    value = str(cli_phase_code or "").strip()
    if value:
        return value
    override = load_phase_override()
    if override:
        return override
    return default
