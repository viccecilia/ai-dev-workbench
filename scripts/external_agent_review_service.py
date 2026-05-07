# scripts/external_agent_review_service.py
# -*- coding: utf-8 -*-

"""
R001-004 External Agent Review Service

功能：
1. 读取 memory/external_agents/inbox/*.json
2. 执行基础风险审核
3. 写入 agent_risk_reviews
4. 更新 external_agent_sources.review_status
5. 输出到 memory/external_agents/reviewed/

运行：
    python -m scripts.external_agent_review_service
"""

from __future__ import annotations

import json
import shutil
import sqlite3
from pathlib import Path
from datetime import datetime


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "runtime" / "dev_console.db"

INBOX_DIR = PROJECT_ROOT / "memory" / "external_agents" / "inbox"
REVIEWED_DIR = PROJECT_ROOT / "memory" / "external_agents" / "reviewed"


DANGEROUS_KEYWORDS = [
    "auto execute shell",
    "run arbitrary command",
    "credential",
    "token steal",
    "delete files",
    "browser control",
    "system hook",
    "self modifying",
]


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def load_profiles() -> list[Path]:
    INBOX_DIR.mkdir(parents=True, exist_ok=True)
    return sorted(INBOX_DIR.glob("*.json"))


def assess_risk(profile: dict) -> dict:
    text = json.dumps(profile, ensure_ascii=False).lower()

    matched = [kw for kw in DANGEROUS_KEYWORDS if kw in text]

    if matched:
        risk_level = "high"
        approved = 0
        notes = f"Matched dangerous keywords: {', '.join(matched)}"
    else:
        risk_level = profile.get("risk_level") or "medium"
        approved = 1
        notes = "No obvious dangerous keywords found. Approved for reviewed stage only."

    return {
        "risk_type": "basic_static_review",
        "risk_level": risk_level,
        "approved": approved,
        "review_notes": notes,
    }


def get_source_id(conn: sqlite3.Connection, agent_name: str, repo_url: str | None) -> int | None:
    cur = conn.cursor()
    cur.execute(
        """
        SELECT id FROM external_agent_sources
        WHERE agent_name = ? AND COALESCE(repo_url, '') = COALESCE(?, '')
        LIMIT 1
        """,
        (agent_name, repo_url),
    )
    row = cur.fetchone()
    return int(row["id"]) if row else None


def write_risk_review(conn: sqlite3.Connection, profile: dict, review: dict) -> None:
    agent_name = profile["agent_name"]
    repo_url = profile.get("repo_url")
    source_id = get_source_id(conn, agent_name, repo_url)

    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO agent_risk_reviews (
            source_id,
            agent_name,
            risk_type,
            risk_level,
            review_notes,
            approved,
            reviewer,
            created_at,
            updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            source_id,
            agent_name,
            review["risk_type"],
            review["risk_level"],
            review["review_notes"],
            review["approved"],
            "external_agent_review_service",
            datetime.utcnow().isoformat(),
            datetime.utcnow().isoformat(),
        ),
    )

    cur.execute(
        """
        UPDATE external_agent_sources
        SET
            review_status = ?,
            status = ?,
            risk_level = ?,
            updated_at = ?
        WHERE agent_name = ?
          AND COALESCE(repo_url, '') = COALESCE(?, '')
        """,
        (
            "reviewed" if review["approved"] else "rejected",
            "reviewed" if review["approved"] else "rejected",
            review["risk_level"],
            datetime.utcnow().isoformat(),
            agent_name,
            repo_url,
        ),
    )

    conn.commit()


def save_reviewed_profile(src_path: Path, profile: dict, review: dict) -> Path:
    REVIEWED_DIR.mkdir(parents=True, exist_ok=True)

    profile["review_status"] = "reviewed" if review["approved"] else "rejected"
    profile["risk_review"] = review
    profile["reviewed_at"] = datetime.utcnow().isoformat()

    out_name = src_path.stem.replace("_profile", "") + "_profile.reviewed.json"
    out_path = REVIEWED_DIR / out_name

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(profile, f, ensure_ascii=False, indent=2)

    return out_path


def main() -> None:
    print("========== EXTERNAL AGENT REVIEW SERVICE ==========")

    profiles = load_profiles()

    if not profiles:
        print("[INFO] No profiles found in inbox.")
        print("========== DONE ==========")
        return

    with get_conn() as conn:
        for path in profiles:
            print(f"[REVIEW] {path.name}")

            with open(path, "r", encoding="utf-8") as f:
                profile = json.load(f)

            review = assess_risk(profile)
            write_risk_review(conn, profile, review)
            reviewed_path = save_reviewed_profile(path, profile, review)

            print(f"[OK] reviewed profile saved: {reviewed_path}")
            print(f"[OK] approved={review['approved']} risk_level={review['risk_level']}")

    print("========== DONE ==========")


if __name__ == "__main__":
    main()