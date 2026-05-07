# scripts/context_skill_injector_service.py
# -*- coding: utf-8 -*-

from __future__ import annotations

from pathlib import Path
from datetime import datetime


PROJECT_ROOT = Path(__file__).resolve().parents[1]

SELECTED_SKILLS_MD = PROJECT_ROOT / "runtime" / "selected_skills" / "CODEX_CONTEXT_SKILLS.md"
DEFAULT_CONTEXT_PATH = PROJECT_ROOT / "CODEX_CONTEXT.md"

INJECT_START = "<!-- WORKBENCH_SELECTED_SKILLS_START -->"
INJECT_END = "<!-- WORKBENCH_SELECTED_SKILLS_END -->"


def read_text(path: Path) -> str:
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8")


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def build_skill_block(skill_md: str) -> str:
    return "\n".join(
        [
            INJECT_START,
            "",
            "# Workbench Selected Skills Injection",
            "",
            f"Injected at: {datetime.utcnow().isoformat()}",
            "",
            skill_md.strip(),
            "",
            INJECT_END,
            "",
        ]
    )


def inject_block(context: str, block: str) -> str:
    if INJECT_START in context and INJECT_END in context:
        before = context.split(INJECT_START)[0].rstrip()
        after = context.split(INJECT_END)[-1].lstrip()
        return before + "\n\n" + block + "\n" + after

    return context.rstrip() + "\n\n" + block


def inject_skills(context_path: Path = DEFAULT_CONTEXT_PATH) -> Path:
    if not SELECTED_SKILLS_MD.exists():
        raise FileNotFoundError(f"selected skills md not found: {SELECTED_SKILLS_MD}")

    context = read_text(context_path)
    skill_md = read_text(SELECTED_SKILLS_MD)

    if not context.strip():
        context = "# CODEX_CONTEXT\n\n"

    block = build_skill_block(skill_md)
    output = inject_block(context, block)

    write_text(context_path, output)

    return context_path


def main() -> None:
    print("========== CONTEXT SKILL INJECTOR ==========")

    path = inject_skills()

    print(f"[OK] injected selected skills into: {path}")
    print("========== DONE ==========")


if __name__ == "__main__":
    main()