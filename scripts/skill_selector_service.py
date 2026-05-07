# scripts/skill_selector_service.py
# -*- coding: utf-8 -*-

from __future__ import annotations

import json
from pathlib import Path
from datetime import datetime


PROJECT_ROOT = Path(__file__).resolve().parents[1]

REGISTRY_PATH = PROJECT_ROOT / "memory" / "skills" / "index" / "skill_registry.json"
OUTPUT_DIR = PROJECT_ROOT / "runtime" / "selected_skills"
OUTPUT_JSON = OUTPUT_DIR / "selected_skills.json"
OUTPUT_MD = OUTPUT_DIR / "CODEX_CONTEXT_SKILLS.md"

SAMPLE_TASK = {
    "task_id": "TASK-R001-017-DEMO",
    "title": "Fix Python service import error",
    "description": "修复 Python service 运行报错，涉及 ModuleNotFoundError、import、scripts service、命令行运行方式。",
    "tags": ["python", "import", "debugging", "execution", "verification", "service"],
}


KEYWORD_MAP = {
    "debugging": ["error", "traceback", "报错", "修复", "modulenotfounderror", "debugging"],
    "execution": ["patch", "edit", "修改", "execution", "file", "service"],
    "verification": ["verify", "test", "检查", "验证", "verification"],
    "planning": ["plan", "task", "拆解", "planning"],
    "architecture": ["architecture", "架构", "blueprint", "system"],
    "context": ["context", "上下文", "retrieval", "repo"],
    "memory": ["memory", "lesson", "经验", "记忆"],
    "review": ["review", "复盘", "检查", "审查"],
}


def load_registry() -> dict:
    if not REGISTRY_PATH.exists():
        raise FileNotFoundError(f"skill registry not found: {REGISTRY_PATH}")

    with open(REGISTRY_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def task_text(task: dict) -> str:
    return " ".join(
        [
            task.get("title", ""),
            task.get("description", ""),
            " ".join(task.get("tags", [])),
        ]
    ).lower()


def score_skill(task: dict, skill: dict) -> int:
    text = task_text(task)

    skill_text = " ".join(
        [
            skill.get("skill_tree_path", ""),
            skill.get("parent_skill", ""),
            skill.get("task_tags", ""),
            skill.get("skill_name", ""),
            skill.get("skill_type", ""),
        ]
    ).lower()

    score = 0

    for tag in task.get("tags", []):
        if tag.lower() in skill_text:
            score += 20

    for group, keywords in KEYWORD_MAP.items():
        if group in skill_text:
            for kw in keywords:
                if kw.lower() in text:
                    score += 10

    score += int(skill.get("priority") or 0) // 10
    score += int(skill.get("reusable_score") or 0)

    return score


def dedupe_by_tree_path(scored: list[dict]) -> list[dict]:
    best = {}

    for item in scored:
        path = item.get("skill_tree_path", "")
        current = best.get(path)

        if current is None or item["match_score"] > current["match_score"]:
            best[path] = item

    return list(best.values())


def select_base_skills(task: dict, registry: dict, limit: int = 5) -> list[dict]:
    scored = []

    for skill in registry.get("skills", []):
        score = score_skill(task, skill)

        if score > 0:
            item = dict(skill)
            item["match_score"] = score
            scored.append(item)

    scored = dedupe_by_tree_path(scored)
    scored.sort(key=lambda x: (-x["match_score"], -int(x.get("priority") or 0)))

    return scored[:limit]


def find_best_skill_by_parent(registry: dict, parent: str) -> dict | None:
    candidates = []

    for skill in registry.get("skills", []):
        if skill.get("parent_skill") == parent:
            item = dict(skill)
            item["match_score"] = 999
            candidates.append(item)

    if not candidates:
        return None

    candidates.sort(key=lambda x: (-int(x.get("priority") or 0), -int(x.get("reusable_score") or 0)))
    return candidates[0]


def ensure_verification_skill(task: dict, registry: dict, selected: list[dict]) -> list[dict]:
    parents = {item.get("parent_skill") for item in selected}

    needs_verification = (
        "debugging" in parents
        or "execution" in parents
        or "verification" in task.get("tags", [])
    )

    has_verification = "verification" in parents

    if needs_verification and not has_verification:
        verification = find_best_skill_by_parent(registry, "verification")
        if verification:
            selected.append(verification)

    return selected


def save_json(task: dict, selected: list[dict]) -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    payload = {
        "generated_at": datetime.utcnow().isoformat(),
        "task": task,
        "selected_count": len(selected),
        "selected_skills": selected,
    }

    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    return OUTPUT_JSON


def build_context_md(task: dict, selected: list[dict]) -> str:
    lines = []

    lines.append("# CODEX Context Skills")
    lines.append("")
    lines.append(f"Generated at: {datetime.utcnow().isoformat()}")
    lines.append("")
    lines.append("## Task")
    lines.append("")
    lines.append(f"- Task ID: {task.get('task_id')}")
    lines.append(f"- Title: {task.get('title')}")
    lines.append(f"- Description: {task.get('description')}")
    lines.append(f"- Tags: {', '.join(task.get('tags', []))}")
    lines.append("")
    lines.append("## Selected Skills")
    lines.append("")

    for skill in selected:
        lines.append(f"### {skill.get('skill_tree_path')}")
        lines.append("")
        lines.append(f"- Source: {skill.get('agent_name')} / {skill.get('skill_name')}")
        lines.append(f"- Parent: {skill.get('parent_skill')}")
        lines.append(f"- Priority: {skill.get('priority')}")
        lines.append(f"- Match Score: {skill.get('match_score')}")
        lines.append(f"- Tags: {skill.get('task_tags')}")
        lines.append(f"- MD Path: {skill.get('md_path')}")
        lines.append("")
        lines.append("Usage guidance:")
        lines.append(f"- Apply this skill when task matches `{skill.get('skill_tree_path')}`.")
        lines.append("- Keep changes minimal, testable, and aligned with the task goal.")
        lines.append("")

    lines.append("## Runtime Rule")
    lines.append("")
    lines.append("- Do not load all skills.")
    lines.append("- Use only the selected skills above.")
    lines.append("- Prefer minimal patching.")
    lines.append("- Always verify after code changes.")
    lines.append("")

    return "\n".join(lines)


def save_context_md(task: dict, selected: list[dict]) -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    content = build_context_md(task, selected)

    with open(OUTPUT_MD, "w", encoding="utf-8") as f:
        f.write(content)

    return OUTPUT_MD


def main() -> None:
    print("========== SKILL SELECTOR SERVICE V2 ==========")

    registry = load_registry()

    selected = select_base_skills(SAMPLE_TASK, registry)
    selected = ensure_verification_skill(SAMPLE_TASK, registry, selected)

    selected.sort(key=lambda x: (-x["match_score"], -int(x.get("priority") or 0)))

    json_path = save_json(SAMPLE_TASK, selected)
    md_path = save_context_md(SAMPLE_TASK, selected)

    print(f"[TASK] {SAMPLE_TASK['task_id']}")
    print(f"[SELECTED] {len(selected)} skills")

    for skill in selected:
        print(
            f"- {skill['skill_tree_path']} | "
            f"{skill['agent_name']} / {skill['skill_name']} | "
            f"score={skill['match_score']}"
        )

    print(f"[OK] json saved: {json_path}")
    print(f"[OK] md saved: {md_path}")
    print("========== DONE ==========")


if __name__ == "__main__":
    main()