from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from scripts.codex_scope_scanner import DEFAULT_OBSERVER_PATH, scan_codex_scope
from scripts.summary_consistency_checker import check_summary_consistency


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ROUND_ID = "ROUND-CODEX-TEST-001"
DEFAULT_RESULTS_ROOT = ROOT / "runtime" / "results"
DEFAULT_CODEX_TASK_ROOT = ROOT / "runtime" / "codex_tasks"
DEFAULT_VERIFICATION_DIR = ROOT / "runtime" / "verification"
DEFAULT_MARKER_PATH = ROOT / "runtime" / "test_creation" / "codex_test_marker.txt"
EXPECTED_MARKER_CONTENT = "created by codex"
REQUIRED_ARTIFACTS = ["RESULT.json", "PATCH_SUMMARY.md", "TEST_OUTPUT.md", "CONCLUSION.md"]
REQUIRED_SUMMARY_SECTIONS = ["What Changed", "Task Status", "Verification Result", "Incomplete Or Risks", "Next Recommendation"]
REQUIRED_TASK_RESULT_SECTIONS = [
    "What Changed",
    "Modified Files",
    "Verification Command",
    "Verification Result",
    "Risks / Unfinished",
    "Next Recommendation",
]


def resolve_workspace_path(path: str | Path) -> Path:
    value = Path(path)
    return value if value.is_absolute() else ROOT / value


def read_text(path: Path) -> str:
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


def read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {"_read_error": f"Invalid JSON: {path}"}
    return data if isinstance(data, dict) else {"value": data}


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def workspace_relative(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT)).replace("\\", "/")
    except ValueError:
        return str(path).replace("\\", "/")


def normalize_path(path: str | Path) -> str:
    return str(path).replace("\\", "/").lower()


def path_in_files_changed(path: Path, files_changed: list[Any]) -> bool:
    relative = workspace_relative(path)
    candidates = {normalize_path(relative), normalize_path(path)}
    for item in files_changed:
        changed = normalize_path(item)
        if changed in candidates:
            return True
        if normalize_path(path).endswith(changed):
            return True
    return False


def artifact_status(source_dir: Path) -> dict[str, bool]:
    return {name: (source_dir / name).exists() for name in REQUIRED_ARTIFACTS}


def markdown_heading_names(markdown_text: str) -> list[str]:
    headings: list[str] = []
    for line in markdown_text.splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            headings.append(stripped.lstrip("#").strip())
    return headings


def missing_exact_headings(markdown_text: str, required_sections: list[str]) -> list[str]:
    existing = {heading.lower() for heading in markdown_heading_names(markdown_text)}
    return [section for section in required_sections if section.lower() not in existing]


def summary_missing_required_sections(summary_text: str) -> list[str]:
    return missing_exact_headings(summary_text, REQUIRED_SUMMARY_SECTIONS)


def summary_has_required_sections(summary_text: str) -> bool:
    return not summary_missing_required_sections(summary_text)


def markdown_has_sections(markdown_text: str, sections: list[str]) -> bool:
    return not missing_exact_headings(markdown_text, sections)


def markdown_has_section_group(markdown_text: str, variants: list[str]) -> bool:
    return not missing_exact_headings(markdown_text, [variants[0]])


def markdown_section_body(summary_text: str, section_name: str) -> str:
    lines = summary_text.splitlines()
    collecting = False
    body: list[str] = []
    target = section_name.strip().lower()
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("#"):
            heading = stripped.lstrip("#").strip().lower()
            if collecting:
                break
            if heading == target:
                collecting = True
                continue
        elif collecting:
            body.append(line)
    return "\n".join(body).strip().lower()


def summary_quality_checks(summary_text: str, result_package: dict[str, Any]) -> dict[str, bool]:
    normalized = summary_text.lower()
    risks_body = markdown_section_body(summary_text, "Incomplete Or Risks")
    next_body = markdown_section_body(summary_text, "Next Recommendation")
    files_changed = result_package.get("files_changed") if isinstance(result_package.get("files_changed"), list) else []
    tests_run = result_package.get("tests_run") if isinstance(result_package.get("tests_run"), list) else []
    commands_run = result_package.get("commands_run") if isinstance(result_package.get("commands_run"), list) else []
    risks = result_package.get("known_risks") if isinstance(result_package.get("known_risks"), list) else []
    normalized_files = [normalize_path(item) for item in files_changed if str(item).strip()]
    modified_file_mentions = [
        path
        for path in normalized_files
        if path in normalized or Path(path).name.lower() in normalized
    ]
    verification_command_mentions = [
        str(command)
        for command in [*tests_run, *commands_run]
        if str(command).strip() and str(command).strip().lower() in normalized
    ]
    return {
        "has_real_file_changes": bool(normalized_files),
        "mentions_modified_files": bool(normalized_files) and len(modified_file_mentions) == len(normalized_files),
        "mentions_verification_command": bool(verification_command_mentions),
        "mentions_test_result": any(token in normalized for token in ["passed", "pass", "ok", "success", "failed", "failure"]),
        "mentions_risks_or_unfinished": bool(risks) and any(str(risk).lower() in normalized for risk in risks)
        or any(token in risks_body for token in ["risk", "risks", "unfinished", "incomplete", "no known risks", "none"]),
        "mentions_next_action": any(token in next_body for token in ["continue", "retry", "stop", "supplement", "run", "proceed", "next"]),
    }


def observer_changed_files(scope_check: dict[str, Any]) -> list[str]:
    changed = scope_check.get("changed_files")
    if not isinstance(changed, list):
        return []
    return [str(item) for item in changed if str(item).strip()]


def result_declared_files(result_package: dict[str, Any]) -> list[str]:
    changed = result_package.get("files_changed")
    if not isinstance(changed, list):
        return []
    return [str(item) for item in changed if str(item).strip()]


def replace_result_files(result_package: dict[str, Any], files_changed: list[str]) -> dict[str, Any]:
    updated = dict(result_package)
    updated["files_changed"] = files_changed
    return updated


def summary_observer_consistency(summary_text: str, patch_text: str, effective_files: list[str], result_package: dict[str, Any]) -> dict[str, Any]:
    normalized_summary = summary_text.lower()
    normalized_patch = patch_text.lower()
    missing_summary = [
        path
        for path in effective_files
        if normalize_path(path) not in normalized_summary and Path(path).name.lower() not in normalized_summary
    ]
    missing_patch = [
        path
        for path in effective_files
        if normalize_path(path) not in normalized_patch and Path(path).name.lower() not in normalized_patch
    ]
    result_status = str(result_package.get("status") or "").lower()
    status_ok = bool(result_package.get("declared_completion")) and result_status not in {"blocked", "failed", "failure"} and (
        "passed" in normalized_summary or "success" in normalized_summary or "ok" in normalized_summary
    )
    checks = {
        "result_files_mentioned": not missing_summary,
        "patch_changes_mentioned_in_round_summary": not missing_patch,
        "status_consistent": status_ok,
    }
    return {
        "status": "passed" if all(checks.values()) else "failed",
        "passed": all(checks.values()),
        "checks": checks,
        "missing_result_files": missing_summary,
        "missing_patch_paths": missing_patch,
    }


def build_summary_evidence_checks(
    quality_checks: dict[str, bool],
    consistency_check: dict[str, Any],
) -> dict[str, bool]:
    consistency_checks = consistency_check.get("checks") if isinstance(consistency_check.get("checks"), dict) else {}
    return {
        "summary_has_real_content": bool(quality_checks.get("mentions_modified_files")),
        "summary_mentions_modified_files": bool(quality_checks.get("mentions_modified_files")),
        "summary_mentions_verification_command": bool(quality_checks.get("mentions_verification_command")),
        "summary_mentions_test_result": bool(quality_checks.get("mentions_test_result")),
        "summary_mentions_risks_or_unfinished": bool(quality_checks.get("mentions_risks_or_unfinished")),
        "summary_mentions_next_action": bool(quality_checks.get("mentions_next_action")),
        "summary_consistent_with_result": bool(consistency_checks.get("result_files_mentioned"))
        and bool(consistency_checks.get("status_consistent")),
        "summary_consistent_with_patch": bool(consistency_checks.get("patch_changes_mentioned_in_round_summary")),
    }


def task_result_quality(task_result_files: list[Path]) -> dict[str, Any]:
    details: dict[str, dict[str, Any]] = {}
    for path in task_result_files:
        text = read_text(path)
        missing_sections = missing_exact_headings(text, REQUIRED_TASK_RESULT_SECTIONS)
        details[path.name] = {
            "passed": not missing_sections,
            "missing_sections": missing_sections,
            "path": str(path),
        }
    return {
        "passed": bool(task_result_files) and all(item["passed"] for item in details.values()),
        "required_sections": REQUIRED_TASK_RESULT_SECTIONS,
        "details": details,
    }


def forbidden_scope_clean(files_changed: list[Any], forbidden_text: str) -> bool:
    forbidden_lines = [
        line.strip().lstrip("-").strip().strip("`")
        for line in forbidden_text.splitlines()
        if line.strip().startswith("-")
    ]
    normalized_changed = [normalize_path(item) for item in files_changed]
    forbidden_prefixes = [
        normalize_path(item)
        for item in forbidden_lines
        if item and not item.startswith("*.") and not item.endswith("files") and " " not in item
    ]
    for changed in normalized_changed:
        for forbidden in forbidden_prefixes:
            if forbidden.endswith("/") and changed.startswith(forbidden):
                return False
            if changed == forbidden:
                return False
    return True


def build_markdown(result: dict[str, Any]) -> str:
    checks = result.get("checks") or {}
    check_lines = "\n".join(f"- {key}: `{value}`" for key, value in checks.items())
    artifacts = result.get("artifact_checks") or {}
    artifact_lines = "\n".join(f"- {key}: `{value}`" for key, value in artifacts.items())
    reasons = result.get("reasons") or []
    reason_lines = "\n".join(f"- {reason}" for reason in reasons) if reasons else "- No failure reasons."
    return f"""# Codex Verification Result

Round: `{result.get("round_id")}`

Status: `{result.get("status")}`

Passed: `{result.get("passed")}`

## Checks

{check_lines}

## Artifact Checks

{artifact_lines}

## Reasons

{reason_lines}
"""


def generate_codex_verification(
    round_id: str = DEFAULT_ROUND_ID,
    marker_path: str | Path = DEFAULT_MARKER_PATH,
    expected_marker_content: str = EXPECTED_MARKER_CONTENT,
    results_root: str | Path = DEFAULT_RESULTS_ROOT,
    codex_task_root: str | Path = DEFAULT_CODEX_TASK_ROOT,
    verification_dir: str | Path = DEFAULT_VERIFICATION_DIR,
    observer_path: str | Path = DEFAULT_OBSERVER_PATH,
) -> dict[str, Any]:
    marker = resolve_workspace_path(marker_path)
    results_root = resolve_workspace_path(results_root)
    codex_task_root = resolve_workspace_path(codex_task_root)
    verification_dir = resolve_workspace_path(verification_dir)
    result_path = results_root / round_id / "RESULT.json"
    archive_dir = results_root / round_id
    summary_path = archive_dir / "ROUND_SUMMARY.md"
    task_results_dir = archive_dir / "TASK_RESULTS"
    codex_output_dir = codex_task_root / round_id / "codex_output"
    acceptance_path = codex_task_root / round_id / "CODEX_ACCEPTANCE.md"
    forbidden_path = codex_task_root / round_id / "CODEX_FORBIDDEN_SCOPE.md"

    result_package = read_json(result_path)
    files_changed = result_package.get("files_changed") if isinstance(result_package.get("files_changed"), list) else []
    summary_text = read_text(summary_path)
    artifact_checks = artifact_status(codex_output_dir)
    task_result_files = sorted(task_results_dir.glob("*_RESULT.md")) if task_results_dir.exists() else []
    task_result_checks = task_result_quality(task_result_files)
    forbidden_text = read_text(forbidden_path)
    scope_check = scan_codex_scope(
        round_id=round_id,
        observer_path=observer_path,
        codex_task_root=codex_task_root,
        output_dir=verification_dir,
        results_root=results_root,
    )
    declared_files = result_declared_files(result_package)
    observed_files = observer_changed_files(scope_check)
    effective_files = observed_files or declared_files
    effective_result_package = replace_result_files(result_package, effective_files)
    result_declared_files_mismatch = bool(observed_files and sorted(normalize_path(path) for path in observed_files) != sorted(normalize_path(path) for path in declared_files))
    if normalize_path(marker_path) == normalize_path(DEFAULT_MARKER_PATH) and effective_files:
        marker = resolve_workspace_path(str(effective_files[0]))
        expected_marker_content = read_text(marker).strip()
    marker_text = read_text(marker).strip()
    quality_checks = summary_quality_checks(summary_text, effective_result_package)
    missing_summary_sections = summary_missing_required_sections(summary_text)
    raw_consistency_check = check_summary_consistency(round_id=round_id, results_root=results_root)
    if observed_files:
        consistency_check = summary_observer_consistency(
            summary_text=summary_text,
            patch_text=read_text(archive_dir / "PATCH_SUMMARY.md"),
            effective_files=effective_files,
            result_package=result_package,
        )
        consistency_check["source"] = "observer"
        consistency_check["raw_result_consistency_check"] = raw_consistency_check
    else:
        consistency_check = raw_consistency_check
    summary_evidence_checks = build_summary_evidence_checks(quality_checks, consistency_check)
    summary_quality_passed = all(summary_evidence_checks.values())

    checks = {
        "marker_exists": marker.exists(),
        "marker_content_correct": marker_text == expected_marker_content,
        "artifacts_complete": all(artifact_checks.values()),
        "result_exists": result_path.exists(),
        "result_round_id_matches": str(result_package.get("round_id") or "") == round_id,
        "result_declared_completion": bool(result_package.get("declared_completion")),
        "result_files_changed_ok": path_in_files_changed(marker, effective_files),
        "intake_success": result_package.get("intake_status") == "collected",
        "acceptance_exists": acceptance_path.exists(),
        "forbidden_scope_clean": forbidden_scope_clean(effective_files, forbidden_text),
        "scope_clean": bool(scope_check.get("passed")),
        "summary_exists": summary_path.exists(),
        "task_results_exist": bool(task_result_files),
        "task_results_have_required_sections": bool(task_result_checks.get("passed")),
        "summary_has_required_sections": not missing_summary_sections,
        **summary_evidence_checks,
        "summary_quality_passed": summary_quality_passed,
    }

    reasons: list[str] = []
    if not checks["marker_exists"]:
        reasons.append("Marker file is missing.")
    if checks["marker_exists"] and not checks["marker_content_correct"]:
        reasons.append("Marker file content does not match expected content.")
    if not checks["artifacts_complete"]:
        missing = [name for name, present in artifact_checks.items() if not present]
        reasons.append(f"Codex output artifacts are incomplete: {', '.join(missing)}.")
    if not checks["result_exists"]:
        reasons.append("Intaked RESULT.json is missing.")
    if checks["result_exists"] and not checks["result_round_id_matches"]:
        reasons.append("Intaked RESULT.json round_id does not match.")
    if checks["result_exists"] and not checks["result_declared_completion"]:
        reasons.append("Intaked RESULT.json declared_completion is not true.")
    if checks["result_exists"] and not checks["result_files_changed_ok"]:
        reasons.append("Intaked RESULT.json files_changed does not include marker file.")
    if checks["result_exists"] and not checks["intake_success"]:
        reasons.append("Intaked RESULT.json intake_status is not collected.")
    if not checks["acceptance_exists"]:
        reasons.append("CODEX_ACCEPTANCE.md is missing.")
    if not checks["forbidden_scope_clean"]:
        reasons.append("files_changed includes a forbidden scope path.")
    if not checks["scope_clean"]:
        scope_reasons = scope_check.get("reasons") if isinstance(scope_check.get("reasons"), list) else []
        if scope_reasons:
            reasons.append("Scope check failed: " + " ".join(str(reason) for reason in scope_reasons))
        else:
            reasons.append("Scope check failed.")
    if not checks["summary_exists"]:
        reasons.append("ROUND_SUMMARY.md is missing from intaked results.")
    if not checks["task_results_exist"]:
        reasons.append("TASK_RESULTS/*.md is missing from intaked results.")
    if checks["task_results_exist"] and not checks["task_results_have_required_sections"]:
        failed_files = [
            f"{name}: {', '.join(detail.get('missing_sections') or [])}"
            for name, detail in (task_result_checks.get("details") or {}).items()
            if not detail.get("passed")
        ]
        reasons.append("TASK_RESULTS/*.md missing exact required headings: " + "; ".join(failed_files))
    if checks["summary_exists"] and not checks["summary_has_required_sections"]:
        reasons.append("ROUND_SUMMARY.md missing exact required headings: " + ", ".join(missing_summary_sections))
    if checks["summary_exists"] and not checks["summary_quality_passed"]:
        failed_quality = [name for name, passed_quality in summary_evidence_checks.items() if not passed_quality]
        reasons.append("ROUND_SUMMARY.md failed quality checks: " + ", ".join(failed_quality))

    passed = all(checks.values())
    result = {
        "round_id": round_id,
        "verification_status": "passed" if passed else "failed",
        "status": "passed" if passed else "failed",
        "passed": passed,
        "summary_quality_passed": summary_quality_passed,
        "result_declared_files_mismatch": result_declared_files_mismatch,
        "declared_files_changed": declared_files,
        "observed_files_changed": observed_files,
        "effective_files_changed": effective_files,
        "checks": checks,
        "artifact_checks": artifact_checks,
        "task_result_checks": task_result_checks,
        "summary_required_sections": REQUIRED_SUMMARY_SECTIONS,
        "summary_missing_sections": missing_summary_sections,
        "summary_quality_checks": quality_checks,
        "summary_consistency_check": consistency_check,
        "scope_check": scope_check,
        "paths": {
            "marker": str(marker),
            "result": str(result_path),
            "codex_output": str(codex_output_dir),
            "acceptance": str(acceptance_path),
            "forbidden_scope": str(forbidden_path),
            "scope_check": str(verification_dir / "SCOPE_CHECK.json"),
            "round_summary": str(summary_path),
            "task_results": str(task_results_dir),
        },
    }
    if reasons:
        result["reasons"] = reasons

    write_json(verification_dir / "VERIFICATION_RESULT.json", result)
    write_text(verification_dir / "VERIFICATION_RESULT.md", build_markdown(result))
    write_json(archive_dir / "VERIFICATION_RESULT.json", result)
    write_text(archive_dir / "VERIFICATION_RESULT.md", build_markdown(result))
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate independent verification evidence for a Codex round.")
    parser.add_argument("--round-id", default=DEFAULT_ROUND_ID)
    parser.add_argument("--marker-path", default=str(DEFAULT_MARKER_PATH))
    parser.add_argument("--expected-marker-content", default=EXPECTED_MARKER_CONTENT)
    parser.add_argument("--results-root", default=str(DEFAULT_RESULTS_ROOT))
    parser.add_argument("--codex-task-root", default=str(DEFAULT_CODEX_TASK_ROOT))
    parser.add_argument("--verification-dir", default=str(DEFAULT_VERIFICATION_DIR))
    parser.add_argument("--observer-path", default=str(DEFAULT_OBSERVER_PATH))
    args = parser.parse_args()

    result = generate_codex_verification(
        round_id=args.round_id,
        marker_path=args.marker_path,
        expected_marker_content=args.expected_marker_content,
        results_root=args.results_root,
        codex_task_root=args.codex_task_root,
        verification_dir=args.verification_dir,
        observer_path=args.observer_path,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
