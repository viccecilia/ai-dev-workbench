from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "runtime" / "dev_console.db"


def _get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _ensure_dir(path: Path):
    path.mkdir(parents=True, exist_ok=True)


def _latest_scan(conn):
    cur = conn.cursor()

    cur.execute("""
    SELECT *
    FROM repo_scan_runs
    ORDER BY id DESC
    LIMIT 1
    """)

    row = cur.fetchone()

    return dict(row) if row else {}


def _recent_tests(conn):

    cur = conn.cursor()

    cur.execute("""
    SELECT id,test_name,result,return_code,created_at
    FROM test_runs
    ORDER BY id DESC
    LIMIT 5
    """)

    rows = cur.fetchall()

    return [dict(r) for r in rows]


def _changed_files(conn):

    cur = conn.cursor()

    cur.execute("""
    SELECT id
    FROM repo_scan_runs
    ORDER BY id DESC
    LIMIT 1
    """)

    row = cur.fetchone()

    if not row:
        return []

    scan_id = row["id"]

    cur.execute("""
    SELECT relative_path
    FROM repo_file_index
    WHERE scan_run_id = ?
    LIMIT 300
    """, (scan_id,))

    rows = cur.fetchall()

    return [r["relative_path"] for r in rows]


def save_code_record(
        project_root: str,
        task_code: str = "",
        note: str = "",
        record_type: str = "manual",
):
    """
    保存代码记录（替代 snapshot）
    """

    conn = _get_conn()

    try:

        scan = _latest_scan(conn)
        tests = _recent_tests(conn)
        files = _changed_files(conn)

        cur = conn.cursor()

        cur.execute("""
        INSERT INTO code_change_records(
            task_code,
            record_type,
            project_root,
            note,
            changed_files
        )
        VALUES (?,?,?,?,?)
        """, (
            task_code,
            record_type,
            project_root,
            note,
            json.dumps(files, ensure_ascii=False)
        ))

        record_id = cur.lastrowid

        conn.commit()

        # 写 docs

        now = datetime.now()

        dir_path = ROOT / "docs" / "code_records" / now.strftime("%Y-%m-%d")

        _ensure_dir(dir_path)

        md_path = dir_path / f"{task_code}_{now.strftime('%H%M%S')}.md"

        text = []

        text.append(f"# Code Record {record_id}")
        text.append("")
        text.append(f"时间: {now}")
        text.append(f"任务: {task_code}")
        text.append(f"说明: {note}")
        text.append("")

        text.append("## 最近扫描")

        if scan:
            text.append(f"file_count: {scan.get('file_count')}")
            text.append(f"added: {scan.get('added_count')}")
            text.append(f"changed: {scan.get('changed_count')}")

        text.append("")

        text.append("## 变更文件")

        for f in files:
            text.append(f"- {f}")

        text.append("")

        text.append("## 最近测试")

        for t in tests:
            text.append(f"- {t['test_name']} {t['result']}")

        md_path.write_text("\n".join(text), encoding="utf-8")

        return {
            "record_id": record_id,
            "md_path": str(md_path)
        }

    finally:
        conn.close()