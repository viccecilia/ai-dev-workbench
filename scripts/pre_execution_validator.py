import os
import sys
import re
import json
from pathlib import Path
from datetime import datetime

# ── Paths ──────────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent.parent
GOV_DIR = ROOT / "runtime" / "governance"
CTX_DIR = ROOT / "runtime" / "context_brain"
VAL_DIR = ROOT / "runtime" / "validation"
NEXT_PROMPT_DIR = ROOT / "runtime" / "next_prompt"

# ── Helpers ────────────────────────────────────────────────────────────────

def read_file(path: Path) -> str:
    """Read a file safely, return empty string if missing."""
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return ""
    except Exception as e:
        return f"[ERROR reading {path.name}: {e}]"


def extract_mentioned_paths(text: str) -> list[str]:
    """Extract file paths mentioned in the prompt text."""
    # Match patterns like file.py, path/to/file.py, TASK-xxx/...
    patterns = re.findall(r'[\w/.-]+\.(?:py|md|yaml|yml|json|txt|cfg|ini|sh|bat|env)', text)
    # Also match paths mentioned in backticks: `path/to/file`
    backtick_paths = re.findall(r'`([\w/.-]+)`', text)
    return list(set(patterns + backtick_paths))


def is_in_project_root(path_str: str) -> bool:
    """Check if a path is within the project root."""
    abs_path = (ROOT / path_str).resolve()
    return ROOT.resolve() in abs_path.parents or abs_path == ROOT.resolve()


def classify_file_allowed(file_path: str, rules: dict) -> str:
    """Classify a file as allowed, forbidden, or unknown."""
    # Check explicit forbidden files
    forbidden = rules.get("forbidden_files", [])
    for f in forbidden:
        if f in file_path or file_path.endswith(f):
            return "forbidden"
    # Check explicit allowed files
    allowed = rules.get("allowed_files", [])
    for a in allowed:
        if a in file_path:
            return "allowed"
    # Check if it's a governance or context file
    governance_prefixes = ["runtime/governance/", "runtime/context_brain/", "runtime/validation/"]
    for prefix in governance_prefixes:
        if file_path.startswith(prefix):
            return "allowed"
    return "unknown"


# ── Validation Functions ──────────────────────────────────────────────────

def validate_governance_files() -> list[dict]:
    """Check that all required governance files exist."""
    issues = []
    required = [
        GOV_DIR / "PERMANENT_RULES.md",
        GOV_DIR / "BLUEPRINT_RULES.md",
        GOV_DIR / "ROUND_RULES.md",
        GOV_DIR / "TEMP_RULES.md",
    ]
    for path in required:
        if not path.exists():
            issues.append({
                "type": "blocking",
                "message": f"Missing governance file: {path.relative_to(ROOT)}",
                "file": str(path.relative_to(ROOT))
            })
        else:
            content = path.read_text(encoding="utf-8").strip()
            if not content:
                issues.append({
                    "type": "warning",
                    "message": f"Governance file is empty: {path.relative_to(ROOT)}",
                    "file": str(path.relative_to(ROOT))
                })
    return issues


def validate_context_brain() -> list[dict]:
    """Check that context brain files exist."""
    issues = []
    required = [
        CTX_DIR / "ROUND_BOOTSTRAP.md",
        CTX_DIR / "CURRENT_BLUEPRINT.md",
    ]
    for path in required:
        if not path.exists():
            issues.append({
                "type": "blocking",
                "message": f"Missing context brain file: {path.relative_to(ROOT)}",
                "file": str(path.relative_to(ROOT))
            })
    return issues


def validate_prompt_file(prompt_path: Path) -> tuple[list[dict], str]:
    """Validate the prompt file content."""
    issues = []
    content = read_file(prompt_path)
    if not content:
        issues.append({
            "type": "blocking",
            "message": f"Prompt file is empty or missing: {prompt_path.relative_to(ROOT)}",
            "file": str(prompt_path.relative_to(ROOT))
        })
        return issues, content

    # Check for forbidden modifications
    forbidden_modifications = [
        "workbench_control_room.py",
        "autonomous_queue_engine.py",
        "context_brain_builder.py",
        "execution_engine_switch.py",
        "governance_builder.py",
    ]
    for forbidden in forbidden_modifications:
        if forbidden in content:
            issues.append({
                "type": "blocking",
                "message": f"Prompt targets forbidden file: {forbidden}",
                "file": forbidden
            })

    # Check for full repo scan
    # Check for full repo scan, but ignore explicit negative instructions
    full_scan_patterns = [
        r"scan\s+(the\s+)?(entire|full|whole|complete)\s+(repo|repository|codebase)",
        r"scan\s+all\s+files",
        r"full\s+repo\s+scan",
        r"扫描\s*(全仓|整个仓库|完整仓库|全部文件|所有文件)",
    ]

    negative_prefix_pattern = re.compile(
        r"(do\s+not|don't|dont|must\s+not|never|禁止|不要|不允许|不可|不能)\s+.{0,40}$",
        re.IGNORECASE,
    )

    def _is_negated_full_scan(match: re.Match, text: str) -> bool:
        """
        Return True when a full-scan phrase is clearly inside a negative instruction.

        Examples:
        - Do not scan full repo
        - don't scan all files
        - 禁止 scan full repo
        - 不要扫描全仓
        """
        window_start = max(0, match.start() - 60)
        prefix = text[window_start:match.start()]
        return bool(negative_prefix_pattern.search(prefix))

    for pattern in full_scan_patterns:
        for match in re.finditer(pattern, content, re.IGNORECASE):
            if _is_negated_full_scan(match, content):
                continue
            issues.append({
                "type": "blocking",
                "message": "Prompt requests full repo scan without explicit governance override",
                "file": "N/A"
            })
            break

    # Extract mentioned file paths and check scope
    mentioned_paths = extract_mentioned_paths(content)
    unique_paths = list(set(mentioned_paths))
    if len(unique_paths) > 15:
        issues.append({
            "type": "warning",
            "message": f"Scope may be too broad: {len(unique_paths)} unique file paths mentioned",
            "file": "N/A"
        })

    # Check governance rules are mentioned or respected
    governance_keywords = ["governance", "PERMANENT_RULES", "BLUEPRINT_RULES", "ROUND_RULES", "TEMP_RULES"]
    has_governance_reference = any(kw in content for kw in governance_keywords)
    if not has_governance_reference:
        issues.append({
            "type": "warning",
            "message": "Prompt does not explicitly reference governance rules",
            "file": "N/A"
        })

    # Check context brain reference
    ctx_keywords = ["context brain", "ROUND_BOOTSTRAP", "CURRENT_BLUEPRINT", "context_brain"]
    has_ctx_reference = any(kw in content for kw in ctx_keywords)
    if not has_ctx_reference:
        issues.append({
            "type": "warning",
            "message": "Prompt does not reference context brain data",
            "file": "N/A"
        })

    return issues, content


def validate_file_existence(mentioned_paths: list[str]) -> list[dict]:
    """Check if mentioned files actually exist."""
    issues = []
    for path_str in mentioned_paths:
        # Skip if it's a directory or has wildcards
        if "*" in path_str or path_str.endswith("/"):
            continue
        # Skip if it's a protocol or URL
        if path_str.startswith("http://") or path_str.startswith("https://"):
            continue
        # Skip paths that are clearly not files
        if not path_str.startswith("runtime/") and not path_str.startswith("scripts/"):
            continue
        file_path = ROOT / path_str
        if file_path.exists():
            continue
        # Check if it's a directory
        if file_path.is_dir():
            continue
        # Could be a new file to be created – that's fine
        # Only flag if it's referenced as existing
        issues.append({
            "type": "info",
            "message": f"Referenced file does not exist yet: {path_str} (may be new file to create)",
            "file": path_str
        })
    return issues


# ── Main ──────────────────────────────────────────────────────────────────

def main():
    # Parse arguments
    args = sys.argv[1:]
    prompt_path_arg = None
    if "--prompt-path" in args:
        idx = args.index("--prompt-path")
        if idx + 1 < len(args):
            prompt_path_arg = args[idx + 1]

    # ── Read Governance Rules ──────────────────────────────────────────
    permanent_rules = read_file(GOV_DIR / "PERMANENT_RULES.md")
    blueprint_rules = read_file(GOV_DIR / "BLUEPRINT_RULES.md")
    round_rules = read_file(GOV_DIR / "ROUND_RULES.md")
    temp_rules = read_file(GOV_DIR / "TEMP_RULES.md")
    bootstrap = read_file(CTX_DIR / "ROUND_BOOTSTRAP.md")

    # ── Collect Validation Results ────────────────────────────────────
    all_issues = []
    blocking_issues = []
    warnings = []
    infos = []

    # 1. Validate governance files exist
    issues = validate_governance_files()
    all_issues.extend(issues)
    for i in issues:
        if i["type"] == "blocking":
            blocking_issues.append(i)
        elif i["type"] == "warning":
            warnings.append(i)
        else:
            infos.append(i)

    # 2. Validate context brain exists
    issues = validate_context_brain()
    all_issues.extend(issues)
    for i in issues:
        if i["type"] == "blocking":
            blocking_issues.append(i)

    # 3. Validate prompt file if provided
    prompt_content = ""
    if prompt_path_arg:
        prompt_path = Path(prompt_path_arg)
        if not prompt_path.is_absolute():
            prompt_path = ROOT / prompt_path_arg
        if prompt_path.exists():
            issues, prompt_content = validate_prompt_file(prompt_path)
            all_issues.extend(issues)
            for i in issues:
                if i["type"] == "blocking":
                    blocking_issues.append(i)
                elif i["type"] == "warning":
                    warnings.append(i)
                else:
                    infos.append(i)
            # Check mentioned files exist
            mentioned = extract_mentioned_paths(prompt_content)
            file_issues = validate_file_existence(mentioned)
            all_issues.extend(file_issues)
            for i in file_issues:
                infos.append(i)
        else:
            blocking_issues.append({
                "type": "blocking",
                "message": f"Prompt path does not exist: {prompt_path_arg}",
                "file": prompt_path_arg
            })

    # 4. Check governance rules content quality
    if permanent_rules and len(permanent_rules.strip()) < 50:
        warnings.append({
            "type": "warning",
            "message": "PERMANENT_RULES.md content is too short or incomplete",
            "file": "runtime/governance/PERMANENT_RULES.md"
        })
    if blueprint_rules and len(blueprint_rules.strip()) < 50:
        warnings.append({
            "type": "warning",
            "message": "BLUEPRINT_RULES.md content is too short or incomplete",
            "file": "runtime/governance/BLUEPRINT_RULES.md"
        })

    # ── Determine Status ──────────────────────────────────────────────
    safe_to_execute = len(blocking_issues) == 0

    # ── Generate Report ───────────────────────────────────────────────
    os.makedirs(VAL_DIR, exist_ok=True)
    report_path = VAL_DIR / "PRE_EXECUTION_VALIDATION.md"

    timestamp = datetime.now().isoformat()
    report_lines = [
        f"# Pre-Execution Validation Report",
        f"",
        f"**Generated At:** {timestamp}",
        f"**Prompt Path:** {prompt_path_arg or 'N/A'}",
        f"",
        f"---",
        f"",
        f"## Validation Status",
        f"",
        f"**Safe to Execute:** `{str(safe_to_execute).lower()}`",
        f"",
        f"---",
        f"",
    ]

    if blocking_issues:
        report_lines.append("## Blocking Issues")
        report_lines.append("")
        for i, issue in enumerate(blocking_issues, 1):
            report_lines.append(f"{i}. **{issue['message']}**")
            if issue["file"] and issue["file"] != "N/A":
                report_lines.append(f"   - File: `{issue['file']}`")
        report_lines.append("")
        report_lines.append("---")
        report_lines.append("")

    if warnings:
        report_lines.append("## Warnings")
        report_lines.append("")
        for i, issue in enumerate(warnings, 1):
            report_lines.append(f"{i}. {issue['message']}")
            if issue["file"] and issue["file"] != "N/A":
                report_lines.append(f"   - File: `{issue['file']}`")
        report_lines.append("")
        report_lines.append("---")
        report_lines.append("")

    if infos:
        report_lines.append("## Informational Notes")
        report_lines.append("")
        for i, issue in enumerate(infos, 1):
            report_lines.append(f"{i}. {issue['message']}")
            if issue["file"] and issue["file"] != "N/A":
                report_lines.append(f"   - File: `{issue['file']}`")
        report_lines.append("")
        report_lines.append("---")
        report_lines.append("")

    if safe_to_execute:
        report_lines.append("## Recommended Human Action")
        report_lines.append("")
        report_lines.append("✅ **Execution is safe to proceed.**")
        report_lines.append("")
        report_lines.append("No blocking issues detected. Review warnings before execution if desired.")
    else:
        report_lines.append("## Recommended Human Action")
        report_lines.append("")
        report_lines.append("🔴 **Human review required before execution.**")
        report_lines.append("")
        report_lines.append("Blocking issues must be resolved before proceeding:")
        for issue in blocking_issues:
            report_lines.append(f"- {issue['message']}")
        report_lines.append("")
        report_lines.append("Resolve the issues listed above and re-run validation.")
        report_lines.append("")
        report_lines.append("```bash")
        report_lines.append(f"python -m scripts.pre_execution_validator --prompt-path {prompt_path_arg or '<path>'}")
        report_lines.append("```")

    report_lines.append("")
    report_lines.append("---")
    report_lines.append("")
    report_lines.append("*End of Pre-Execution Validation Report*")

    report_text = "\n".join(report_lines)
    report_path.write_text(report_text, encoding="utf-8")

    print(f"\n{'=' * 60}")
    print(f"Pre-Execution Validation Complete")
    print(f"{'=' * 60}")
    print(f"Safe to Execute: {safe_to_execute}")
    print(f"Blocking Issues: {len(blocking_issues)}")
    print(f"Warnings: {len(warnings)}")
    print(f"Report: {report_path.relative_to(ROOT)}")
    print(f"{'=' * 60}\n")

    # Print summary
    for issue in blocking_issues:
        print(f"  ❌ {issue['message']}")
    for issue in warnings:
        print(f"  ⚠️  {issue['message']}")
    for issue in infos:
        print(f"  ℹ️  {issue['message']}")

    return 0 if safe_to_execute else 1


if __name__ == "__main__":
    sys.exit(main())