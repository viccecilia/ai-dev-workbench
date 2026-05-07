# scripts/verify_external_agent_import.py
# -*- coding: utf-8 -*-

from __future__ import annotations

import sqlite3
from pathlib import Path
from datetime import datetime


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "runtime" / "dev_console.db"

ACTIVE_DIR = PROJECT_ROOT / "memory" / "external_agents" / "active"
ARCHIVE_DIR = PROJECT_ROOT / "archives"
REPORT_PATH = ARCHIVE_DIR / "R001_external_agent_import_report.md"

MIN_SOURCES = 6
MIN_REVIEWS = 6
MIN_ACTIVE_SKILLS = 18
MIN_ACTIVE_FILES = 18


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def count(conn: sqlite3.Connection, sql: str) -> int:
    cur = conn.cursor()
    cur.execute(sql)
    row = cur.fetchone()
    return int(row[0]) if row else 0


def fetch_skills_by_agent(conn: sqlite3.Connection):
    cur = conn.cursor()
    cur.execute(
        """
        SELECT agent_name, COUNT(*) AS skill_count
        FROM external_agent_skills
        WHERE status = 'active'
        GROUP BY agent_name
        ORDER BY agent_name
        """
    )
    return cur.fetchall()


def fetch_sources(conn: sqlite3.Connection):
    cur = conn.cursor()
    cur.execute(
        """
        SELECT agent_name, category, risk_level, status, review_status
        FROM external_agent_sources
        ORDER BY agent_name
        """
    )
    return cur.fetchall()


def verify_files() -> list[str]:
    ACTIVE_DIR.mkdir(parents=True, exist_ok=True)
    return sorted([p.name for p in ACTIVE_DIR.glob("*.json")])


def build_report(
    source_count: int,
    review_count: int,
    skill_count: int,
    active_files: list[str],
    skills_by_agent,
    sources,
    passed: bool,
) -> str:
    lines = []

    lines.append("# R001 External Agent Import Report")
    lines.append("")
    lines.append(f"生成时间：{datetime.utcnow().isoformat()}")
    lines.append("")
    lines.append("## 1. 验证目标")
    lines.append("")
    lines.append("验证批量 External Agent Import 是否完成闭环：")
    lines.append("")
    lines.append("external agents -> seed/scan -> inbox -> review -> reviewed -> extract -> active")
    lines.append("")
    lines.append("## 2. 最低通过标准")
    lines.append("")
    lines.append(f"- external_agent_sources >= {MIN_SOURCES}")
    lines.append(f"- agent_risk_reviews >= {MIN_REVIEWS}")
    lines.append(f"- external_agent_skills active >= {MIN_ACTIVE_SKILLS}")
    lines.append(f"- active skill json files >= {MIN_ACTIVE_FILES}")
    lines.append("")
    lines.append("## 3. 当前验证结果")
    lines.append("")
    lines.append(f"- external_agent_sources: {source_count}")
    lines.append(f"- agent_risk_reviews: {review_count}")
    lines.append(f"- external_agent_skills active: {skill_count}")
    lines.append(f"- active skill json files: {len(active_files)}")
    lines.append("")
    lines.append("## 4. Agent Sources")
    lines.append("")
    for row in sources:
        lines.append(
            f"- {row['agent_name']} | "
            f"{row['category']} | "
            f"risk={row['risk_level']} | "
            f"status={row['status']} | "
            f"review={row['review_status']}"
        )
    lines.append("")
    lines.append("## 5. Active Skills by Agent")
    lines.append("")
    for row in skills_by_agent:
        lines.append(f"- {row['agent_name']}: {row['skill_count']}")
    lines.append("")
    lines.append("## 6. Active Skill Files")
    lines.append("")
    for name in active_files:
        lines.append(f"- {name}")
    lines.append("")
    lines.append("## 7. 最终结论")
    lines.append("")
    lines.append("PASSED" if passed else "FAILED")
    lines.append("")
    lines.append("## 8. 阶段意义")
    lines.append("")
    lines.append("Workbench 已从单一 OpenHands 导入，升级为批量 External Agent Skill Import。")
    lines.append("当前仍保持安全边界：inbox -> reviewed -> active，只吸收技能，不直接放权。")
    lines.append("")

    return "\n".join(lines)


def main() -> None:
    print("========== VERIFY EXTERNAL AGENT IMPORT FULL ==========")

    with get_conn() as conn:
        source_count = count(conn, "SELECT COUNT(*) FROM external_agent_sources")
        review_count = count(conn, "SELECT COUNT(*) FROM agent_risk_reviews")
        skill_count = count(
            conn,
            "SELECT COUNT(*) FROM external_agent_skills WHERE status = 'active'",
        )
        skills_by_agent = fetch_skills_by_agent(conn)
        sources = fetch_sources(conn)

    active_files = verify_files()

    passed = (
        source_count >= MIN_SOURCES
        and review_count >= MIN_REVIEWS
        and skill_count >= MIN_ACTIVE_SKILLS
        and len(active_files) >= MIN_ACTIVE_FILES
    )

    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
    report = build_report(
        source_count,
        review_count,
        skill_count,
        active_files,
        skills_by_agent,
        sources,
        passed,
    )

    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write(report)

    print(f"[DB] external_agent_sources: {source_count}")
    print(f"[DB] agent_risk_reviews: {review_count}")
    print(f"[DB] external_agent_skills active: {skill_count}")
    print(f"[FILE] active skill json files: {len(active_files)}")

    print("[SKILLS BY AGENT]")
    for row in skills_by_agent:
        print(f"  - {row['agent_name']}: {row['skill_count']}")

    print(f"[RESULT] {'PASSED' if passed else 'FAILED'}")
    print(f"[OK] report saved: {REPORT_PATH}")
    print("========== DONE ==========")


if __name__ == "__main__":
    main()