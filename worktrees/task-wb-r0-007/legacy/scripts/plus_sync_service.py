# -*- coding: utf-8 -*-
from __future__ import annotations

import json
import shutil
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "runtime" / "dev_console.db"
INBOX = ROOT / "plus_sync" / "inbox"
ARCHIVE = ROOT / "plus_sync" / "archive"
PROJECT_MAP = ROOT / "docs" / "project_map"

ALLOWED_SQL = {
    "project_modules.sql": "project_modules",
    "project_tables.sql": "project_tables",
    "project_flows.sql": "project_flows",
    "shared_components.sql": "shared_components",
}
ALLOWED_MD = {
    "PROJECT_OVERVIEW.md",
    "MODULE_INDEX.md",
    "TABLE_INDEX.md",
    "FLOW_INDEX.md",
    "SHARED_COMPONENTS.md",
    "CURRENT_GAPS.md",
    "NEXT_RECOMMENDATION.md",
}

def _conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def discover_batches() -> list[str]:
    INBOX.mkdir(parents=True, exist_ok=True)
    return sorted([p.name for p in INBOX.iterdir() if p.is_dir()])

def sync_batch(batch_name: str) -> dict:
    batch_dir = INBOX / batch_name
    if not batch_dir.exists():
        raise FileNotFoundError(f"未找到回传批次目录：{batch_dir}")

    sql_files = []
    md_files = []
    imported_tables = []
    copied_docs = []
    errors = []

    conn = _conn()
    try:
        cur = conn.cursor()

        for item in batch_dir.iterdir():
            if item.is_file() and item.name in ALLOWED_SQL:
                sql_text = item.read_text(encoding="utf-8", errors="ignore")
                if sql_text.strip():
                    try:
                        cur.executescript(sql_text)
                        imported_tables.append(ALLOWED_SQL[item.name])
                        sql_files.append(item.name)
                    except Exception as e:
                        errors.append({
                            "file": item.name,
                            "error": str(e),
                        })

            if item.is_file() and item.name in ALLOWED_MD:
                try:
                    PROJECT_MAP.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(item, PROJECT_MAP / item.name)
                    md_files.append(item.name)
                    copied_docs.append(str(PROJECT_MAP / item.name))
                except Exception as e:
                    errors.append({
                        "file": item.name,
                        "error": str(e),
                    })

        cur.execute(
            """
            INSERT INTO project_sync_logs(batch_name, sql_files, md_files, imported_tables, summary)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                batch_name,
                json.dumps(sql_files, ensure_ascii=False),
                json.dumps(md_files, ensure_ascii=False),
                json.dumps(imported_tables, ensure_ascii=False),
                f"导入 SQL {len(sql_files)} 个，复制 MD {len(md_files)} 个，错误 {len(errors)} 个",
            ),
        )
        conn.commit()
    finally:
        conn.close()

    archive_dir = ARCHIVE / batch_name
    archive_dir.parent.mkdir(parents=True, exist_ok=True)
    if archive_dir.exists():
        shutil.rmtree(archive_dir)
    shutil.move(str(batch_dir), str(archive_dir))

    return {
        "batch_name": batch_name,
        "sql_files": sql_files,
        "md_files": md_files,
        "imported_tables": imported_tables,
        "copied_docs": copied_docs,
        "errors": errors,
        "archive_dir": str(archive_dir),
    }

if __name__ == "__main__":
    batches = discover_batches()
    if not batches:
        print("plus_sync/inbox 下没有可同步的批次目录。")
    else:
        result = sync_batch(batches[0])
        print(result)
