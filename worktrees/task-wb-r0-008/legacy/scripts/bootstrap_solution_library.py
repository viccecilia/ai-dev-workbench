from __future__ import annotations

import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "runtime" / "dev_console.db"
DOCS_ROOT = ROOT / "docs" / "solution_library"


def ensure_dirs() -> None:
    (ROOT / "runtime").mkdir(parents=True, exist_ok=True)
    for folder in [
        DOCS_ROOT,
        DOCS_ROOT / "ui_layout",
        DOCS_ROOT / "sqlite_schema",
        DOCS_ROOT / "workflow_state",
        DOCS_ROOT / "task_engine",
        DOCS_ROOT / "test_validation",
        DOCS_ROOT / "reusable_components",
    ]:
        folder.mkdir(parents=True, exist_ok=True)


def create_tables() -> None:
    conn = sqlite3.connect(DB_PATH)
    try:
        cur = conn.cursor()
        cur.execute("""
        CREATE TABLE IF NOT EXISTS solution_patterns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pattern_code TEXT NOT NULL UNIQUE,
            title TEXT NOT NULL,
            pattern_level TEXT NOT NULL DEFAULT 'standard',
            category_l1 TEXT NOT NULL,
            category_l2 TEXT NOT NULL,
            project_scope TEXT NOT NULL DEFAULT 'general',
            problem_pattern TEXT NOT NULL,
            root_cause TEXT,
            solution_summary TEXT NOT NULL,
            solution_steps TEXT NOT NULL,
            applicable_scope TEXT,
            do_not_use_when TEXT,
            related_files TEXT,
            related_tables TEXT,
            related_tags TEXT,
            validation_rules TEXT,
            success_rate REAL DEFAULT 0,
            reuse_count INTEGER DEFAULT 0,
            is_active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """)
        cur.execute("""
        CREATE TABLE IF NOT EXISTS solution_cases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            case_code TEXT NOT NULL UNIQUE,
            pattern_code TEXT,
            task_code TEXT,
            project_name TEXT,
            module_name TEXT,
            problem_snapshot TEXT NOT NULL,
            fix_actions TEXT NOT NULL,
            result_summary TEXT,
            validation_result TEXT,
            is_success INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(pattern_code) REFERENCES solution_patterns(pattern_code)
        )
        """)
        cur.execute("""
        CREATE TABLE IF NOT EXISTS solution_links (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pattern_code TEXT NOT NULL,
            link_type TEXT NOT NULL,
            link_value TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(pattern_code) REFERENCES solution_patterns(pattern_code)
        )
        """)
        conn.commit()
    finally:
        conn.close()


def write_docs() -> None:
    (DOCS_ROOT / "README.md").write_text(
        "# Solution Library\n\n方法库目录。SQL 做索引，Markdown 做说明。\n",
        encoding="utf-8",
    )
    (DOCS_ROOT / "categories.md").write_text(
        "# Categories\n\n- ui_layout\n- sqlite_schema\n- workflow_state\n- task_engine\n- test_validation\n- reusable_components\n",
        encoding="utf-8",
    )


def main() -> None:
    ensure_dirs()
    create_tables()
    write_docs()
    print("方法库基础目录与表结构已创建完成。")


if __name__ == "__main__":
    main()
