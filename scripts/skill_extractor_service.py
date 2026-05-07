# scripts/skill_extractor_service.py
# -*- coding: utf-8 -*-

"""
R001-005 Skill Extractor MVP

功能：
1. 读取 reviewed agent profiles
2. 提取 importable_skills
3. 写入 external_agent_skills table
4. 输出 active skill json

运行:
python -m scripts.skill_extractor_service
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from datetime import datetime


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "runtime" / "dev_console.db"

REVIEWED_DIR = PROJECT_ROOT / "memory" / "external_agents" / "reviewed"
ACTIVE_DIR = PROJECT_ROOT / "memory" / "external_agents" / "active"


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def load_reviewed_profiles():
    REVIEWED_DIR.mkdir(parents=True, exist_ok=True)
    return sorted(REVIEWED_DIR.glob("*.json"))


def get_source_id(conn, agent_name, repo_url):
    cur = conn.cursor()

    cur.execute(
        """
        SELECT id
        FROM external_agent_sources
        WHERE agent_name = ?
        AND repo_url = ?
        LIMIT 1
        """,
        (agent_name, repo_url)
    )

    row = cur.fetchone()

    if row:
        return row["id"]

    return None


def build_skill_payload(agent_name, skill_name):
    templates = {
        "planning": {
            "skill_type": "planning",
            "prompt_template": "Break task into executable subtasks before coding.",
            "workflow_pattern": "analyze -> decompose -> execute"
        },
        "execution": {
            "skill_type": "execution",
            "prompt_template": "Safely patch code with minimal file changes.",
            "workflow_pattern": "read -> patch -> validate"
        },
        "verification": {
            "skill_type": "verification",
            "prompt_template": "Run tests and validate output after execution.",
            "workflow_pattern": "execute -> test -> verify"
        }
    }

    base = templates.get(skill_name, {
        "skill_type": "generic",
        "prompt_template": "Generic reusable skill.",
        "workflow_pattern": "analyze -> execute"
    })

    return {
        "agent_name": agent_name,
        "skill_name": skill_name,
        **base
    }


def insert_skill(conn, source_id, skill_payload):
    cur = conn.cursor()

    cur.execute(
        """
        INSERT OR IGNORE INTO external_agent_skills (
            source_id,
            agent_name,
            skill_name,
            skill_type,
            skill_summary,
            prompt_template,
            workflow_pattern,
            risk_level,
            status,
            reusable_score
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            source_id,
            skill_payload["agent_name"],
            skill_payload["skill_name"],
            skill_payload["skill_type"],
            f"Imported from {skill_payload['agent_name']}",
            skill_payload["prompt_template"],
            skill_payload["workflow_pattern"],
            "low",
            "active",
            8
        )
    )

    conn.commit()


def save_active_skill(skill_payload):
    ACTIVE_DIR.mkdir(parents=True, exist_ok=True)

    filename = (
        f"{skill_payload['agent_name'].lower()}_"
        f"{skill_payload['skill_name']}.json"
    )

    file_path = ACTIVE_DIR / filename

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(skill_payload, f, ensure_ascii=False, indent=2)

    return file_path


def main():
    print("========== SKILL EXTRACTOR ==========")

    profiles = load_reviewed_profiles()

    if not profiles:
        print("[INFO] no reviewed profiles found")
        return

    with get_conn() as conn:
        for profile_path in profiles:
            print(f"[LOAD] {profile_path.name}")

            with open(profile_path, "r", encoding="utf-8") as f:
                profile = json.load(f)

            if profile.get("review_status") != "reviewed":
                print(f"[SKIP] not approved: {profile['agent_name']}")
                continue

            source_id = get_source_id(
                conn,
                profile["agent_name"],
                profile["repo_url"]
            )

            skills = profile.get("importable_skills", [])

            for skill_name in skills:
                skill_payload = build_skill_payload(
                    profile["agent_name"],
                    skill_name
                )

                insert_skill(conn, source_id, skill_payload)

                file_path = save_active_skill(skill_payload)

                print(
                    f"[OK] extracted: "
                    f"{skill_name} -> {file_path}"
                )

    print("========== DONE ==========")


if __name__ == "__main__":
    main()