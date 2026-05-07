from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

RUNTIME_DIR = ROOT / "runtime"
CONTEXT_DIR = RUNTIME_DIR / "context_brain"

BLUEPRINT_FILE = ROOT / "WORKBENCH_BLUEPRINT_MASTER_R4.md"
HANDOFF_FILE = ROOT / "WORKBENCH_R004_R005_HANDOFF.md"


# -------------------------
# utils
# -------------------------
def safe_read(path: Path) -> str:
    if not path.exists():
        return ""
    try:
        return path.read_text(encoding="utf-8")
    except Exception as e:
        return f"[READ_ERROR] {path.name}: {e}"


def safe_list_files(path: Path) -> list[Path]:
    if not path.exists():
        return []
    try:
        return [p for p in path.rglob("*") if p.is_file()]
    except Exception:
        return []


def write_text(path: Path, content: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


# -------------------------
# collectors
# -------------------------
def collect_runtime_summary() -> dict:
    targets = [
        "results",
        "next_prompt",
        "execution_engine",
        "codex_result_review",
        "visual_review",
        "retry",
        "token_usage",
    ]

    data = {}

    for folder in targets:
        folder_path = RUNTIME_DIR / folder
        files = safe_list_files(folder_path)

        data[folder] = {
            "count": len(files),
            "latest_files": [str(f.relative_to(ROOT)) for f in files[:10]]
        }

    return data


def collect_recent_failures() -> list[str]:
    failures = []

    retry_dir = RUNTIME_DIR / "retry"
    files = safe_list_files(retry_dir)

    for f in files[:10]:
        failures.append(f"Retry Exists: {f.name}")

    if not failures:
        failures.append("No retry failures found.")

    failures.extend([
        "Do not modify Streamlit session_state after widget creation",
        "Do not allow task routing drift",
        "Do not create hallucinated UI rewrites",
        "Do not pollute prompt context"
    ])

    return failures


def collect_capabilities(runtime_summary: dict) -> list[str]:
    capabilities = []

    if runtime_summary["execution_engine"]["count"] > 0:
        capabilities.append("Execution engine routing")

    if runtime_summary["results"]["count"] > 0:
        capabilities.append("Result artifact ingestion")

    if runtime_summary["codex_result_review"]["count"] > 0:
        capabilities.append("Code review pipeline")

    if runtime_summary["visual_review"]["count"] > 0:
        capabilities.append("Visual review pipeline")

    if runtime_summary["next_prompt"]["count"] > 0:
        capabilities.append("Prompt generation")

    capabilities.append("Task isolation")
    capabilities.append("Artifact isolation")

    return capabilities


def collect_borrowable_skills() -> list[str]:
    return [
        "Artifact Viewer",
        "Execution Router",
        "Prompt Generator",
        "Retry Pipeline",
        "Visual Review Pipeline",
        "Task Routing",
    ]


def collect_last_round_summary() -> str:
    handoff = safe_read(HANDOFF_FILE)

    if handoff:
        return handoff[:2000]

    return "No previous round summary found."


# -------------------------
# builders
# -------------------------
def build_current_blueprint():
    content = safe_read(BLUEPRINT_FILE)

    if not content:
        content = "Blueprint file not found."

    write_text(
        CONTEXT_DIR / "CURRENT_BLUEPRINT.md",
        content
    )


def build_capability_index(runtime_summary):
    capabilities = collect_capabilities(runtime_summary)

    content = "# CAPABILITY_INDEX\n\n"

    for c in capabilities:
        content += f"- {c}\n"

    write_text(
        CONTEXT_DIR / "CAPABILITY_INDEX.md",
        content
    )


def build_borrowable_skills():
    skills = collect_borrowable_skills()

    content = "# BORROWABLE_SKILLS\n\n"

    for s in skills:
        content += f"- {s}\n"

    write_text(
        CONTEXT_DIR / "BORROWABLE_SKILLS.md",
        content
    )


def build_problem_solving_os():
    content = """
# PROBLEM_SOLVING_OS

Current execution loop:

Task Input
→ Prompt Generation
→ Execution Engine
→ Result Import
→ Code Review
→ Visual Review
→ Retry
→ Context Update
"""

    write_text(
        CONTEXT_DIR / "PROBLEM_SOLVING_OS.md",
        content
    )


def build_recent_failures():
    failures = collect_recent_failures()

    content = "# RECENT_FAILURES\n\n"

    for f in failures:
        content += f"- {f}\n"

    write_text(
        CONTEXT_DIR / "RECENT_FAILURES.md",
        content
    )


def build_last_round_summary():
    summary = collect_last_round_summary()

    content = f"# LAST_ROUND_SUMMARY\n\n{summary}"

    write_text(
        CONTEXT_DIR / "LAST_ROUND_SUMMARY.md",
        content
    )


def build_round_bootstrap(runtime_summary):
    capabilities = collect_capabilities(runtime_summary)
    failures = collect_recent_failures()
    summary = collect_last_round_summary()

    content = f"""
# ROUND_BOOTSTRAP

Generated At:
{datetime.now().isoformat()}

---

## Current Phase
R005 Context Brain

---

## Current Blueprint
See CURRENT_BLUEPRINT.md

---

## Known Capabilities
"""

    for c in capabilities:
        content += f"- {c}\n"

    content += "\n## Recent Failures\n"

    for f in failures:
        content += f"- {f}\n"

    content += "\n## Last Round Summary\n"
    content += summary[:1500]

    content += """

---

## Recommended Next Task
TASK-R005-002-CONTEXT-BRAIN-TAB

---

## Guardrails
- Do not hallucinate React UI
- Do not rewrite unrelated modules
- Do not break routing
- Do not mutate session state incorrectly
"""

    write_text(
        CONTEXT_DIR / "ROUND_BOOTSTRAP.md",
        content
    )


# -------------------------
# main
# -------------------------
def main():
    print("========== CONTEXT BRAIN BUILD START ==========")

    CONTEXT_DIR.mkdir(parents=True, exist_ok=True)

    runtime_summary = collect_runtime_summary()

    build_current_blueprint()
    build_capability_index(runtime_summary)
    build_borrowable_skills()
    build_problem_solving_os()
    build_recent_failures()
    build_last_round_summary()
    build_round_bootstrap(runtime_summary)

    print("\nGenerated files:")

    for f in safe_list_files(CONTEXT_DIR):
        print(f"- {f.relative_to(ROOT)}")

    print("\n========== CONTEXT BRAIN BUILD COMPLETE ==========")


if __name__ == "__main__":
    main()