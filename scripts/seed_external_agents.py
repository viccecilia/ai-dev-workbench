# scripts/seed_external_agents.py
# -*- coding: utf-8 -*-

"""
R001-008 Seed External Agents

一次性导入第一批开源 agent metadata。

运行：
    python -m scripts.seed_external_agents
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from datetime import datetime


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "runtime" / "dev_console.db"
INBOX_DIR = PROJECT_ROOT / "memory" / "external_agents" / "inbox"


AGENTS = [
    {
        "agent_name": "OpenHands",
        "repo_url": "https://github.com/All-Hands-AI/OpenHands",
        "homepage_url": "https://www.all-hands.dev/",
        "category": "software_engineering_agent",
        "description": "Open source autonomous software engineering agent.",
        "risk_level": "medium",
        "source_type": "github",
        "core_strengths": ["sandbox execution", "tool orchestration", "multi-step planning"],
        "importable_skills": ["planning", "execution", "verification"],
    },
    {
        "agent_name": "SWE-Agent",
        "repo_url": "https://github.com/SWE-agent/SWE-agent",
        "homepage_url": "",
        "category": "software_engineering_agent",
        "description": "Agent workflow focused on resolving software engineering issues.",
        "risk_level": "medium",
        "source_type": "github",
        "core_strengths": ["issue repair", "patch workflow", "test feedback loop"],
        "importable_skills": ["debugging", "execution", "verification"],
    },
    {
        "agent_name": "Aider",
        "repo_url": "https://github.com/Aider-AI/aider",
        "homepage_url": "",
        "category": "coding_assistant",
        "description": "AI pair programming workflow with git-aware code editing.",
        "risk_level": "low",
        "source_type": "github",
        "core_strengths": ["diff editing", "git workflow", "minimal patching"],
        "importable_skills": ["execution", "patching", "review"],
    },
    {
        "agent_name": "Continue",
        "repo_url": "https://github.com/continuedev/continue",
        "homepage_url": "",
        "category": "ide_agent",
        "description": "Open-source IDE assistant with context and retrieval workflow.",
        "risk_level": "low",
        "source_type": "github",
        "core_strengths": ["context retrieval", "IDE workflow", "codebase navigation"],
        "importable_skills": ["context", "retrieval", "planning"],
    },
    {
        "agent_name": "AutoGPT",
        "repo_url": "https://github.com/Significant-Gravitas/AutoGPT",
        "homepage_url": "",
        "category": "general_agent",
        "description": "General autonomous agent framework, useful for historical workflow study.",
        "risk_level": "medium",
        "source_type": "github",
        "core_strengths": ["agent loop", "tool use", "goal decomposition"],
        "importable_skills": ["planning", "execution", "memory"],
    },
    {
        "agent_name": "GPT-Pilot",
        "repo_url": "https://github.com/Pythagora-io/gpt-pilot",
        "homepage_url": "",
        "category": "app_generation_agent",
        "description": "Agent workflow for building applications from product requirements.",
        "risk_level": "medium",
        "source_type": "github",
        "core_strengths": ["app generation", "requirements breakdown", "development loop"],
        "importable_skills": ["planning", "architecture", "execution"],
    },
]


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def save_agent_to_db(conn: sqlite3.Connection, agent: dict) -> None:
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
            source_type,
            created_at,
            updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            agent["agent_name"],
            agent["repo_url"],
            agent.get("homepage_url", ""),
            agent["category"],
            agent["description"],
            agent["risk_level"],
            "inbox",
            "pending",
            agent["source_type"],
            datetime.utcnow().isoformat(),
            datetime.utcnow().isoformat(),
        ),
    )

    conn.commit()


def save_profile(agent: dict) -> Path:
    INBOX_DIR.mkdir(parents=True, exist_ok=True)

    profile = {
        "agent_name": agent["agent_name"],
        "repo_url": agent["repo_url"],
        "homepage_url": agent.get("homepage_url", ""),
        "category": agent["category"],
        "description": agent["description"],
        "core_strengths": agent["core_strengths"],
        "importable_skills": agent["importable_skills"],
        "risk_level": agent["risk_level"],
        "review_status": "pending",
        "created_at": datetime.utcnow().isoformat(),
    }

    filename = f"{agent['agent_name'].lower().replace(' ', '_').replace('-', '_')}_profile.json"
    path = INBOX_DIR / filename

    with open(path, "w", encoding="utf-8") as f:
        json.dump(profile, f, ensure_ascii=False, indent=2)

    return path


def main() -> None:
    print("========== SEED EXTERNAL AGENTS ==========")

    with get_conn() as conn:
        for agent in AGENTS:
            save_agent_to_db(conn, agent)
            path = save_profile(agent)
            print(f"[OK] seeded: {agent['agent_name']} -> {path}")

    print("========== DONE ==========")


if __name__ == "__main__":
    main()