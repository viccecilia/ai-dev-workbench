I'll create the script `scripts/context_brain_builder.py` that builds the first version of Workbench Context Brain.

```python
#!/usr/bin/env python3
"""
context_brain_builder.py
Builds the first version of Workbench Context Brain by aggregating runtime state.
"""

import os
import json
from datetime import datetime

# Base paths
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNTIME_DIR = os.path.join(PROJECT_ROOT, "runtime")
CONTEXT_BRAIN_DIR = os.path.join(RUNTIME_DIR, "context_brain")
RESULTS_DIR = os.path.join(RUNTIME_DIR, "results")
NEXT_PROMPT_DIR = os.path.join(RUNTIME_DIR, "next_prompt")
EXECUTION_ENGINE_DIR = os.path.join(RUNTIME_DIR, "execution_engine")
CODEX_REVIEW_DIR = os.path.join(RUNTIME_DIR, "codex_result_review")
VISUAL_REVIEW_DIR = os.path.join(RUNTIME_DIR, "visual_review")
RETRY_DIR = os.path.join(RUNTIME_DIR, "retry")
TOKEN_USAGE_DIR = os.path.join(RUNTIME_DIR, "token_usage")

# Blueprint sources
BLUEPRINT_MASTER = os.path.join(PROJECT_ROOT, "WORKBENCH_BLUEPRINT_MASTER_R4.md")
HANDOFF_DOC = os.path.join(PROJECT_ROOT, "WORKBENCH_R004_R005_HANDOFF.md")


def safe_read_file(filepath):
    """Read file content safely; return empty string if missing."""
    if not os.path.exists(filepath):
        return ""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return f.read()
    except Exception:
        return ""


def safe_read_dir_files(dirpath, extension=""):
    """Read all files in directory; return list of (filename, content)."""
    if not os.path.isdir(dirpath):
        return []
    results = []
    for fname in os.listdir(dirpath):
        if extension and not fname.endswith(extension):
            continue
        fpath = os.path.join(dirpath, fname)
        if os.path.isfile(fpath):
            content = safe_read_file(fpath)
            results.append((fname, content))
    return results


def ensure_dir(path):
    """Create directory if it doesn't exist."""
    os.makedirs(path, exist_ok=True)


def write_file(filepath, content):
    """Write content to file with UTF-8 encoding."""
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)


def aggregate_runtime_data():
    """Read and return aggregated data from runtime folders."""
    data = {
        "blueprint_master": safe_read_file(BLUEPRINT_MASTER),
        "handoff_doc": safe_read_file(HANDOFF_DOC),
        "results": safe_read_dir_files(RESULTS_DIR),
        "next_prompt": safe_read_dir_files(NEXT_PROMPT_DIR),
        "execution_engine": safe_read_dir_files(EXECUTION_ENGINE_DIR),
        "codex_review": safe_read_dir_files(CODEX_REVIEW_DIR),
        "visual_review": safe_read_dir_files(VISUAL_REVIEW_DIR),
        "retry": safe_read_dir_files(RETRY_DIR),
        "token_usage": safe_read_dir_files(TOKEN_USAGE_DIR),
    }
    return data


def extract_document_titles(files_list):
    """Extract document/section titles from file names."""
    titles = []
    for fname, _ in files_list:
        name_without_ext = os.path.splitext(fname)[0]
        titles.append(name_without_ext.replace("_", " ").title())
    return titles


def extract_capabilities(data):
    """Extract known capabilities from runtime data."""
    capabilities = set()

    # From execution engine outputs
    for fname, content in data["execution_engine"]:
        if "capability" in content.lower() or "action" in content.lower():
            # Extract lines mentioning capabilities
            for line in content.split("\n"):
                if any(kw in line.lower() for kw in ["capability", "action:", "function:"]):
                    capabilities.add(line.strip())

    # From codex reviews
    for fname, content in data["codex_review"]:
        if "capability" in content.lower() or "can" in content.lower():
            for line in content.split("\n"):
                if "capability" in line.lower() or "can " in line.lower():
                    capabilities.add(line.strip())

    return list(capabilities) if capabilities else ["No capabilities extracted yet"]


def extract_failures(data):
    """Extract recent failures from retry and error logs."""
    failures = []
    for fname, content in data["retry"]:
        if "fail" in content.lower() or "error" in content.lower() or "exception" in content.lower():
            lines = content.split("\n")
            for line in lines[:5]:  # First few lines describe failure
                if any(kw in line.lower() for kw in ["fail", "error", "exception", "issue"]):
                    failures.append(f"[{fname}] {line.strip()}")

    for fname, content in data["results"]:
        if "fail" in content.lower() or "error" in content.lower():
            lines = content.split("\n")
            for line in lines[:3]:
                if any(kw in line.lower() for kw in ["fail", "error", "exception"]):
                    failures.append(f"[{fname}] {line.strip()}")

    return failures if failures else ["No failures recorded"]


def extract_last_summary(data):
    """Extract or generate last round summary from handoff doc or results."""
    if data["handoff_doc"]:
        # Extract first meaningful paragraph
        paragraphs = data["handoff_doc"].split("\n\n")
        for p in paragraphs:
            clean = p.strip()
            if len(clean) > 50 and not clean.startswith("#"):
                return clean[:1000]

    if data["results"]:
        result_summaries = []
        for fname, content in data["results"][:3]:
            first_line = content.split("\n")[0][:200] if content else ""
            result_summaries.append(f"{fname}: {first_line}")
        return "\n".join(result_summaries)

    return "No previous round summary found"


def extract_borrow_skills(data):
    """Identify skills that can be borrowed from previous rounds."""
    skills = []
    if data["blueprint_master"]:
        # Look for skill sections
        lines = data["blueprint_master"].split("\n")
        in_skills = False
        for line in lines:
            if "skill" in line.lower() and ("-" in line or "#" in line):
                skills.append(line.strip())
            if "capability" in line.lower() and "-" in line:
                skills.append(line.strip())

    for fname, content in data["codex_review"]:
        if "skill" in content.lower() or "technique" in content.lower():
            for line in content.split("\n"):
                if any(kw in line.lower() for kw in ["skill:", "technique:", "method:"]):
                    skills.append(line.strip())

    return skills if skills else ["Basic file I/O operations", "Markdown generation", "Runtime state aggregation"]


def build_current_blueprint(data):
    """Build CURRENT_BLUEPRINT.md."""
    content = """# Current Blueprint

## Version
R004 → R005 Transition

## Active Blueprint
"""
    if data["blueprint_master"]:
        content += data["blueprint_master"][:2000] + "\n"
    else:
        content += "WORKBENCH_BLUEPRINT_MASTER_R4.md not found\n"

    if data["handoff_doc"]:
        content += "\n## Handoff Details\n"
        content += data["handoff_doc"][:1000] + "\n"

    content += "\n## Active Tasks\n"
    for fname, _ in data["execution_engine"]:
        content += f"- {fname}\n"

    content += "\n## Pending Reviews\n"
    for fname, _ in data["codex_review"]:
        content += f"- {fname}\n"
    for fname, _ in data["visual_review"]:
        content += f"- {fname}\n"

    return content


def build_capability_index(data):
    """Build CAPABILITY_INDEX.md."""
    capabilities = extract_capabilities(data)
    content = """# Capability Index

## Available Capabilities
"""
    for cap in capabilities:
        content += f"- {cap}\n"

    content += "\n## Task Domains Covered\n"
    domains = set()
    for fname, _ in data["results"]:
        name = os.path.splitext(fname)[0].replace("_", " ").title()
        domains.add(name)
    for d in sorted(domains):
        content += f"- {d}\n"

    return content


def build_borrowable_skills(data):
    """Build BORROWABLE_SKILLS.md."""
    skills = extract_borrow_skills(data)
    content = """# Borrowable Skills

## Available Skills from Previous Rounds
"""
    for i, skill in enumerate(skills, 1):
        content += f"{i}. {skill}\n"

    content += "\n## Skill Transfer Notes\n"
    content += "- Skills are directly borrowable without modification\n"
    content += "- Context window constraints apply (max ~128K tokens)\n"
    content += "- Prefer recent skills over older ones\n"

    return content


def build_problem_solving_os(data):
    """Build PROBLEM_SOLVING_OS.md."""
    content = """# Problem Solving OS

## Current State
"""
    # Check execution engine state
    engine_files = [f[0] for f in data["execution_engine"]]
    for ef in engine_files:
        content += f"- {ef}: active\n"

    content += "\n## Task Queue\n"
    for fname, content_data in data["next_prompt"]:
        first_line = content_data.split("\n")[0][:100] if content_data else "empty"
        content += f"- {fname}: {first_line}\n"

    content += "\n## Processing Loop\n"
    content += "1. Read next task from task queue\n"
    content += "2. Generate solution\n"
    content += "3. Execute code\n"
    content += "4. Review output\n"
    content += "5. Handle failures/retries\n"
    content += "6. Update context brain\n"

    return content


def build_recent_failures(data):
    """Build RECENT_FAILURES.md."""
    failures = extract_failures(data)
    content = """# Recent Failures

## Failure Log
"""
    for fail in failures:
        content += f"- {fail}\n"

    content += "\n## Resolution Status\n"
    retry_files = [f[0] for f in data["retry"]]
    if retry_files:
        content += "- Retries pending:\n"
        for rf in retry_files:
            content += f"  - {rf}\n"
    else:
        content += "- No pending retries\n"

    return content


def build_last_round_summary(data):
    """Build LAST_ROUND_SUMMARY.md."""
    summary = extract_last_summary(data)
    content = """# Last Round Summary

## Summary
"""
    content += summary + "\n"

    content += "\n## Completed Items\n"
    for fname, _ in data["results"][:10]:
        content += f"- {fname}\n"

    content += "\n## Token Usage\n"
    for fname, content_data in data["token_usage"]:
        content += f"- {fname}: {content_data[:200]}\n"

    return content


def build_round_bootstrap(data):
    """Build ROUND_BOOTSTRAP.md with all required sections."""
    capabilities = extract_capabilities(data)
    skills = extract_borrow_skills(data)
    failures = extract_failures(data)
    summary = extract_last_summary(data)

    # Determine current phase
    if data["blueprint_master"]:
        if "R005" in data["blueprint_master"]:
            phase = "R005 - Context Brain"
        elif "R004" in data["blueprint_master"]:
            phase = "R004 → R005 Transition"
        else:
            phase = "Active round (unknown number)"
    else:
        phase = "Initial bootstrap"

    content = f"""# ROUND_BOOTSTRAP.md

## 1. Current Phase
{phase}

## 2. Current Blueprint
"""
    if data["blueprint_master"]:
        content += data["blueprint_master"][:500] + "\n"
    else:
        content += "No blueprint found\n"

    content += "\n## 3. Known Capabilities\n"
    for cap in capabilities:
        content += f"- {cap}\n"
    if not capabilities:
        content += "- No capabilities extracted\n"

    content += "\n## 4. Borrowable Skills\n"
    for skill in skills:
        content += f"- {skill}\n"
    if not skills:
        content += "- None identified\n"

    content += "\n## 5. Recent Failures\n"
    for fail in failures:
        content += f"- {fail}\n"
    if not failures:
        content += "- None\n"

    content += f"""
## 6. Last Round Summary
{summary}

## 7. Recommended Next Task
1. Generate CURRENT_BLUEPRINT.md for context initialization
2. Validate context brain output consistency
3. Feed context brain to next prompt generator

## 8. Guardrails
- Do not hallucinate React UI
- Do not rewrite unrelated modules
- Do not modify Streamlit session_state after widget creation
- Do not allow task routing drift
- Do not pollute prompts with unrelated historical context

## Generated
Timestamp: {datetime.now().isoformat()}
"""

    return content


def main():
    """Main execution function."""
    try:
        # Ensure context brain directory exists
        ensure_dir(CONTEXT_BRAIN_DIR)

        # Aggregate all runtime data
        data = aggregate_runtime_data()

        # Build all brain files
        files_to_generate = {
            "CURRENT_BLUEPRINT.md": build_current_blueprint,
            "CAPABILITY_INDEX.md": build_capability_index,
            "BORROWABLE_SKILLS.md": build_borrowable_skills,
            "PROBLEM_SOLVING_OS.md": build_problem_solving_os,
            "RECENT_FAILURES.md": build_recent_failures,
            "LAST_ROUND_SUMMARY.md": build_last_round_summary,
            "ROUND_BOOTSTRAP.md": build_round_bootstrap,
        }

        generated_paths = []
        for filename, builder_func in files_to_generate.items():
            filepath = os.path.join(CONTEXT_BRAIN_DIR, filename)
            content = builder_func(data)
            write_file(filepath, content)
            generated_paths.append(filepath)
            print(f"Generated: {filepath}")

        print("\nContext Brain build complete.")
        return 0

    except Exception as e:
        print(f"Error building context brain: {e}")
        return 1


if __name__ == "__main__":
    exit(main())
```

The script:
1. Creates `runtime/context_brain/` if missing
2. Reads all existing runtime folders safely (doesn't fail if they don't exist)
3. Builds 7 context brain files with aggregated runtime state
4. ROUND_BOOTSTRAP.md includes all 8 required sections with guardrails
5. All files use UTF-8 encoding
6. Run with `python -m scripts.context_brain_builder`