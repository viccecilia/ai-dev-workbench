# scripts/skill_tree_builder_service.py
# -*- coding: utf-8 -*-

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from datetime import datetime


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "runtime" / "dev_console.db"

SKILLS_DIR = PROJECT_ROOT / "memory" / "skills"
INDEX_DIR = SKILLS_DIR / "index"

REGISTRY_PATH = INDEX_DIR / "skill_registry.json"
TREE_MD_PATH = INDEX_DIR / "skill_tree.md"


SKILL_TYPE_MAP = {
    "planning": {
        "tree_path": "planning/task_decomposition",
        "parent": "planning",
        "tags": "planning,task,decomposition,round",
        "priority": 70,
    },
    "architecture": {
        "tree_path": "architecture/system_design",
        "parent": "architecture",
        "tags": "architecture,blueprint,module,design",
        "priority": 80,
    },
    "execution": {
        "tree_path": "execution/safe_patch",
        "parent": "execution",
        "tags": "execution,patch,file-edit,codex",
        "priority": 75,
    },
    "patching": {
        "tree_path": "execution/minimal_patch",
        "parent": "execution",
        "tags": "patching,diff,minimal-change,git",
        "priority": 80,
    },
    "debugging": {
        "tree_path": "debugging/traceback_repair",
        "parent": "debugging",
        "tags": "debugging,traceback,error,repair",
        "priority": 85,
    },
    "verification": {
        "tree_path": "verification/test_feedback_loop",
        "parent": "verification",
        "tags": "verification,test,check,quality",
        "priority": 85,
    },
    "review": {
        "tree_path": "review/code_review",
        "parent": "review",
        "tags": "review,quality,diff,inspection",
        "priority": 75,
    },
    "context": {
        "tree_path": "context/context_pack",
        "parent": "context",
        "tags": "context,repo-scan,retrieval,codex-context",
        "priority": 85,
    },
    "retrieval": {
        "tree_path": "context/retrieval",
        "parent": "context",
        "tags": "retrieval,context,search,index",
        "priority": 80,
    },
    "memory": {
        "tree_path": "memory/lesson_memory",
        "parent": "memory",
        "tags": "memory,lesson,reusable-pattern,knowledge",
        "priority": 80,
    },
}


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def ensure_dirs() -> None:
    SKILLS_DIR.mkdir(parents=True, exist_ok=True)
    INDEX_DIR.mkdir(parents=True, exist_ok=True)


def fetch_active_skills(conn: sqlite3.Connection) -> list[sqlite3.Row]:
    cur = conn.cursor()
    cur.execute(
        """
        SELECT
            id,
            agent_name,
            skill_name,
            skill_type,
            skill_summary,
            prompt_template,
            workflow_pattern,
            risk_level,
            status,
            reusable_score
        FROM external_agent_skills
        WHERE status = 'active'
        ORDER BY skill_type, agent_name, skill_name
        """
    )
    return list(cur.fetchall())


def classify_skill(row: sqlite3.Row) -> dict:
    raw_type = (row["skill_type"] or "").lower().strip()
    raw_name = (row["skill_name"] or "").lower().strip()

    # 如果 skill_type 是 generic，就回退用 skill_name 分类
    if not raw_type or raw_type == "generic":
        skill_key = raw_name
    else:
        skill_key = raw_type

    meta = SKILL_TYPE_MAP.get(
        skill_key,
        {
            "tree_path": f"generic/{skill_key or 'unknown'}",
            "parent": "generic",
            "tags": f"generic,{skill_key or 'unknown'}",
            "priority": 50,
        },
    )

    return {
        "skill_tree_path": meta["tree_path"],
        "skill_level": "leaf",
        "parent_skill": meta["parent"],
        "inject_scope": "codex_context",
        "task_tags": meta["tags"],
        "priority": meta["priority"],
    }


def update_skill_index_fields(conn: sqlite3.Connection, skill_id: int, classified: dict) -> None:
    conn.execute(
        """
        UPDATE external_agent_skills
        SET
            skill_tree_path = ?,
            skill_level = ?,
            parent_skill = ?,
            inject_scope = ?,
            task_tags = ?,
            priority = ?,
            updated_at = ?
        WHERE id = ?
        """,
        (
            classified["skill_tree_path"],
            classified["skill_level"],
            classified["parent_skill"],
            classified["inject_scope"],
            classified["task_tags"],
            classified["priority"],
            datetime.utcnow().isoformat(),
            skill_id,
        ),
    )
    conn.commit()


def safe_filename(text: str) -> str:
    return (
        text.lower()
        .replace(" ", "_")
        .replace("-", "_")
        .replace("/", "_")
        .replace("\\", "_")
    )


def build_skill_md(row: sqlite3.Row, classified: dict) -> str:
    return f"""# Skill: {row["agent_name"]} / {row["skill_name"]}

## Tree Path

{classified["skill_tree_path"]}

## Level

{classified["skill_level"]}

## Parent Skill

{classified["parent_skill"]}

## Inject Scope

{classified["inject_scope"]}

## Task Tags

{classified["task_tags"]}

## Priority

{classified["priority"]}

## Source Agent

{row["agent_name"]}

## Skill Type

{row["skill_type"]}

## Summary

{row["skill_summary"] or ""}

## Prompt Template

{row["prompt_template"] or ""}

## Workflow Pattern

{row["workflow_pattern"] or ""}

## Risk Level

{row["risk_level"] or "unknown"}

## Reusable Score

{row["reusable_score"] or 0}
"""


def save_skill_md(row: sqlite3.Row, classified: dict) -> Path:
    tree_path = classified["skill_tree_path"]
    folder = SKILLS_DIR / tree_path
    folder.mkdir(parents=True, exist_ok=True)

    filename = f"{safe_filename(row['agent_name'])}_{safe_filename(row['skill_name'])}.md"
    path = folder / filename

    with open(path, "w", encoding="utf-8") as f:
        f.write(build_skill_md(row, classified))

    return path


def build_registry_item(row: sqlite3.Row, classified: dict, md_path: Path) -> dict:
    return {
        "id": row["id"],
        "agent_name": row["agent_name"],
        "skill_name": row["skill_name"],
        "skill_type": row["skill_type"],
        "skill_tree_path": classified["skill_tree_path"],
        "skill_level": classified["skill_level"],
        "parent_skill": classified["parent_skill"],
        "inject_scope": classified["inject_scope"],
        "task_tags": classified["task_tags"],
        "priority": classified["priority"],
        "risk_level": row["risk_level"],
        "reusable_score": row["reusable_score"],
        "md_path": str(md_path.relative_to(PROJECT_ROOT)),
    }


def save_registry(items: list[dict]) -> None:
    registry = {
        "generated_at": datetime.utcnow().isoformat(),
        "total_skills": len(items),
        "skills": items,
    }

    with open(REGISTRY_PATH, "w", encoding="utf-8") as f:
        json.dump(registry, f, ensure_ascii=False, indent=2)


def save_tree_md(items: list[dict]) -> None:
    grouped: dict[str, list[dict]] = {}

    for item in items:
        parent = item["parent_skill"]
        grouped.setdefault(parent, []).append(item)

    lines = []
    lines.append("# Skill Tree Index")
    lines.append("")
    lines.append(f"Generated at: {datetime.utcnow().isoformat()}")
    lines.append("")
    lines.append("## Overview")
    lines.append("")
    lines.append(f"- Total active skills: {len(items)}")
    lines.append("")
    lines.append("## Skill Tree")
    lines.append("")

    for parent in sorted(grouped.keys()):
        lines.append(f"### {parent}")
        lines.append("")
        for item in sorted(grouped[parent], key=lambda x: (-x["priority"], x["agent_name"])):
            lines.append(
                f"- `{item['skill_tree_path']}` "
                f"[{item['agent_name']} / {item['skill_name']}] "
                f"priority={item['priority']} "
                f"tags={item['task_tags']}"
            )
        lines.append("")

    with open(TREE_MD_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def main() -> None:
    print("========== SKILL TREE BUILDER SERVICE ==========")

    ensure_dirs()

    registry_items = []

    with get_conn() as conn:
        rows = fetch_active_skills(conn)

        if not rows:
            print("[INFO] no active skills found")
            return

        for row in rows:
            classified = classify_skill(row)
            update_skill_index_fields(conn, row["id"], classified)
            md_path = save_skill_md(row, classified)
            item = build_registry_item(row, classified, md_path)
            registry_items.append(item)

            print(
                f"[OK] {row['agent_name']} / {row['skill_name']} "
                f"-> {classified['skill_tree_path']}"
            )

    save_registry(registry_items)
    save_tree_md(registry_items)

    print(f"[OK] registry saved: {REGISTRY_PATH}")
    print(f"[OK] skill tree md saved: {TREE_MD_PATH}")
    print("========== DONE ==========")


if __name__ == "__main__":
    main()