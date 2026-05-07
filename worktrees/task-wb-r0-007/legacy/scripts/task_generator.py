
from __future__ import annotations

import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "runtime" / "dev_console.db"
PROJECT_MAP_DIR = ROOT / "docs" / "project_map"


def _conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def ensure_dev_tasks_table() -> None:
    conn = _conn()
    try:
        cur = conn.cursor()
        cur.execute("""
        CREATE TABLE IF NOT EXISTS dev_tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_code TEXT NOT NULL UNIQUE,
            title TEXT NOT NULL,
            description TEXT,
            priority TEXT DEFAULT 'P1',
            status TEXT DEFAULT 'pending',
            related_files TEXT,
            related_tables TEXT,
            tests_to_run TEXT,
            done_definition TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """)
        conn.commit()
    finally:
        conn.close()


def _read_md(name: str) -> str:
    path = PROJECT_MAP_DIR / name
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8", errors="ignore")


def _get_top_modules(limit: int = 80) -> list[dict]:
    conn = _conn()
    try:
        cur = conn.cursor()
        cur.execute("""
        SELECT module_code, module_name, module_type, file_path, summary
        FROM project_modules
        ORDER BY id DESC
        LIMIT ?
        """, (limit,))
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()


def generate_seed_tasks(prefix: str = "TASK-P0-") -> list[dict]:
    modules = _get_top_modules(80)
    next_rec = _read_md("NEXT_RECOMMENDATION.md")

    candidates: list[tuple[int, dict]] = []
    for m in modules:
        fp = (m.get("file_path") or "").lower()
        score = 0
        if "dispatch" in fp:
            score += 4
        if "publish" in fp:
            score += 4
        if "location" in fp:
            score += 3
        if "repo/" in fp or fp.startswith("repo/"):
            score += 2
        if "portal_" in fp:
            score += 2
        if "db.py" in fp:
            score += 2
        if score > 0:
            candidates.append((score, m))

    candidates.sort(key=lambda x: (-x[0], x[1]["file_path"]))

    tasks = []
    for idx, (_, m) in enumerate(candidates[:12], start=1):
        task_code = f"{prefix}{idx:03d}"
        tests_to_run = ""
        if m["file_path"].endswith(".py"):
            tests_to_run = f'python -m py_compile "{m["file_path"]}"'

        tasks.append({
            "task_code": task_code,
            "title": f"处理模块 {m['module_name']}",
            "description": f"基于当前项目说明与建议修改，优先处理文件 {m['file_path']}。\n\n参考建议：\n{next_rec[:500]}",
            "priority": "P0" if idx <= 3 else "P1",
            "status": "pending",
            "related_files": m["file_path"],
            "related_tables": "",
            "tests_to_run": tests_to_run,
            "done_definition": f"完成 {m['file_path']} 的本轮修复，并通过基本验证。",
        })
    return tasks


def save_tasks(tasks: list[dict]) -> dict:
    ensure_dev_tasks_table()
    conn = _conn()
    inserted = 0
    updated = 0
    try:
        cur = conn.cursor()
        for t in tasks:
            cur.execute("SELECT id FROM dev_tasks WHERE task_code = ?", (t["task_code"],))
            exists = cur.fetchone()

            if exists:
                cur.execute("""
                UPDATE dev_tasks
                SET title = ?, description = ?, priority = ?, status = ?,
                    related_files = ?, related_tables = ?, tests_to_run = ?,
                    done_definition = ?, updated_at = CURRENT_TIMESTAMP
                WHERE task_code = ?
                """, (
                    t["title"], t["description"], t["priority"], t["status"],
                    t["related_files"], t["related_tables"], t["tests_to_run"],
                    t["done_definition"], t["task_code"],
                ))
                updated += 1
            else:
                cur.execute("""
                INSERT INTO dev_tasks(
                    task_code, title, description, priority, status,
                    related_files, related_tables, tests_to_run, done_definition
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    t["task_code"], t["title"], t["description"], t["priority"], t["status"],
                    t["related_files"], t["related_tables"], t["tests_to_run"], t["done_definition"],
                ))
                inserted += 1
        conn.commit()
    finally:
        conn.close()

    return {
        "inserted": inserted,
        "updated": updated,
        "total": len(tasks),
        "task_codes": [t["task_code"] for t in tasks],
    }
