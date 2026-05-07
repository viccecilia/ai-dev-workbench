# scripts/init_external_agent_tables.py
# -*- coding: utf-8 -*-

"""
R001-001: Init External Agent Tables

用途：
- 创建 external_agent_sources
- 创建 external_agent_skills
- 创建 agent_risk_reviews

运行方式：
    python -m scripts.init_external_agent_tables
"""

from __future__ import annotations

import sqlite3
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "runtime" / "dev_console.db"


def ensure_runtime_dir() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def get_conn() -> sqlite3.Connection:
    ensure_runtime_dir()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_external_agent_tables(conn: sqlite3.Connection) -> None:
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS external_agent_sources (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            agent_name TEXT NOT NULL,
            repo_url TEXT,
            homepage_url TEXT,
            category TEXT,
            description TEXT,
            risk_level TEXT DEFAULT 'unknown',
            status TEXT DEFAULT 'inbox',
            review_status TEXT DEFAULT 'pending',
            source_type TEXT DEFAULT 'github',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(agent_name, repo_url)
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS external_agent_skills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_id INTEGER,
            agent_name TEXT NOT NULL,
            skill_name TEXT NOT NULL,
            skill_type TEXT,
            skill_summary TEXT,
            prompt_template TEXT,
            workflow_pattern TEXT,
            risk_level TEXT DEFAULT 'unknown',
            status TEXT DEFAULT 'candidate',
            reusable_score INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(agent_name, skill_name),
            FOREIGN KEY(source_id) REFERENCES external_agent_sources(id)
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS agent_risk_reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_id INTEGER,
            agent_name TEXT NOT NULL,
            risk_type TEXT,
            risk_level TEXT DEFAULT 'unknown',
            review_notes TEXT,
            approved INTEGER DEFAULT 0,
            reviewer TEXT DEFAULT 'human',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(source_id) REFERENCES external_agent_sources(id)
        )
        """
    )

    conn.commit()


def main() -> None:
    print("========== INIT EXTERNAL AGENT TABLES ==========")
    print(f"DB_PATH = {DB_PATH}")

    with get_conn() as conn:
        init_external_agent_tables(conn)

    print("[OK] external_agent_sources created")
    print("[OK] external_agent_skills created")
    print("[OK] agent_risk_reviews created")
    print("========== DONE ==========")


if __name__ == "__main__":
    main()