# scripts/external_agent_scanner.py
# -*- coding: utf-8 -*-

"""
R001-003 External Agent Scanner MVP

功能：
1. 手动输入 external agent metadata
2. 写入 external_agent_sources table
3. 生成 profile json
4. 存入 memory/external_agents/inbox/

运行:
python -m scripts.external_agent_scanner
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from datetime import datetime


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "runtime" / "dev_console.db"

INBOX_DIR = PROJECT_ROOT / "memory" / "external_agents" / "inbox"


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def get_sample_agent():
    """
    第一轮先固定扫描 OpenHands
    后续再改成 CLI 输入 / GitHub API
    """

    return {
        "agent_name": "OpenHands",
        "repo_url": "https://github.com/All-Hands-AI/OpenHands",
        "homepage_url": "https://www.all-hands.dev/",
        "category": "software_engineering_agent",
        "description": "Open source autonomous software engineering agent",
        "risk_level": "medium",
        "source_type": "github",
    }


def save_to_db(conn, agent):
    cur = conn.cursor()

    cur.execute(
        """
        INSERT OR IGNORE INTO external_agent_sources (
            agent_name,
            repo_url,
            homepage_url,
            category,
            description,
            risk_level,
            status,
            review_status,
            source_type
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            agent["agent_name"],
            agent["repo_url"],
            agent["homepage_url"],
            agent["category"],
            agent["description"],
            agent["risk_level"],
            "inbox",
            "pending",
            agent["source_type"],
        )
    )

    conn.commit()


def build_profile(agent):
    return {
        "agent_name": agent["agent_name"],
        "repo_url": agent["repo_url"],
        "homepage_url": agent["homepage_url"],
        "category": agent["category"],
        "description": agent["description"],
        "core_strengths": [
            "sandbox execution",
            "multi-step reasoning",
            "tool orchestration"
        ],
        "importable_skills": [
            "planning",
            "execution",
            "verification"
        ],
        "risk_level": agent["risk_level"],
        "review_status": "pending",
        "created_at": datetime.utcnow().isoformat()
    }


def save_profile(profile):
    INBOX_DIR.mkdir(parents=True, exist_ok=True)

    file_name = f"{profile['agent_name'].lower()}_profile.json"
    file_path = INBOX_DIR / file_name

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(profile, f, ensure_ascii=False, indent=2)

    return file_path


def main():
    print("========== EXTERNAL AGENT SCANNER ==========")

    agent = get_sample_agent()

    print(f"[SCAN] {agent['agent_name']}")

    with get_conn() as conn:
        save_to_db(conn, agent)

    profile = build_profile(agent)
    file_path = save_profile(profile)

    print(f"[OK] DB imported: {agent['agent_name']}")
    print(f"[OK] Profile saved: {file_path}")

    print("========== DONE ==========")


if __name__ == "__main__":
    main()