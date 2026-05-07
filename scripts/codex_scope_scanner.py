from __future__ import annotations

import argparse
import fnmatch
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OBSERVER_PATH = ROOT / "runtime" / "observer" / "LATEST_FILE_CHANGES.json"
DEFAULT_CODEX_TASK_ROOT = ROOT / "runtime" / "codex_tasks"
DEFAULT_VERIFICATION_DIR = ROOT / "runtime" / "verification"
DEFAULT_RESULTS_ROOT = ROOT / "runtime" / "results"


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def resolve_workspace_path(path: str | Path) -> Path:
    value = Path(path)
    return value if value.is_absolute() else ROOT / value


def read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return {"_read_error": str(exc)}
    return data if isinstance(data, dict) else {"value": data}


def read_text(path: Path) -> str:
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def normalize_path(path: str | Path) -> str:
    normalized = str(path).replace("\\", "/").strip().strip("`").strip()
    while normalized.startswith("./"):
        normalized = normalized[2:]
    return normalized.lower()


def clean_scope_item(raw: str) -> str:
    item = raw.strip().lstrip("-").strip()
    if ":" in item and not item.lower().startswith(("runtime/", "workbench_", "scripts/", "ui/")):
        item = item.split(":", 1)[1].strip()
    if "`" in item:
        parts = item.split("`")
        if len(parts) >= 3:
            item = parts[1]
    return item.strip().strip("`").strip()


def looks_like_scope_item(item: str) -> bool:
    value = item.strip().strip("`").strip()
    if not value:
        return False
    lowered = value.lower()
    if lowered in {"text", "json", "markdown", "allowed", "codex may modify", "target scope from the ui goal"}:
        return False
    if lowered.startswith("#"):
        return False
    if " " in value and not any(token in value for token in ["*."]):
        return False
    return bool(re.search(r"[/\\]", value) or "*" in value or value.endswith(".db"))


def extract_scope_candidates(text: str) -> list[str]:
    candidates: list[str] = []
    in_fence = False
    in_allowed_block = False
    for raw_line in text.splitlines():
        stripped = raw_line.strip()
        lowered = stripped.lower()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if lowered.startswith(("allowed:", "allowed scope:", "target scope")) or "may modify" in lowered:
            in_allowed_block = True
            continue
        if in_allowed_block and ("may read" in lowered or lowered.startswith("# forbidden")):
            in_allowed_block = False
        item = clean_scope_item(stripped)
        if stripped.startswith("-") or in_fence or in_allowed_block:
            if looks_like_scope_item(item):
                candidates.append(item)
            continue
        if looks_like_scope_item(item):
            candidates.append(item)
    return list(dict.fromkeys(candidates))


def parse_allowed_modify_scope(text: str) -> list[str]:
    items: list[str] = []
    in_modify_section = False
    for line in text.splitlines():
        lower = line.strip().lower()
        if "may modify" in lower:
            in_modify_section = True
            continue
        if in_modify_section and "may read" in lower:
            break
        if in_modify_section and line.strip().startswith("-"):
            item = clean_scope_item(line)
            if item:
                items.append(item)
    if items:
        return items
    fallback = [clean_scope_item(line) for line in text.splitlines() if line.strip().startswith("-") and clean_scope_item(line)]
    filtered = [item for item in fallback if looks_like_scope_item(item)]
    if filtered:
        return filtered
    return extract_scope_candidates(text)


def parse_forbidden_scope(text: str) -> list[str]:
    items: list[str] = []
    for line in text.splitlines():
        if not line.strip().startswith("-"):
            continue
        item = clean_scope_item(line)
        if not item:
            continue
        if item.lower() == "database files":
            items.append("*.db")
            items.append("*.sqlite")
            items.append("*.sqlite3")
            continue
        if "business application code" in item.lower() or "api calling logic" in item.lower():
            continue
        items.append(item)
    return items


def observer_round_id_matches(changes: dict[str, Any], round_id: str) -> bool:
    observed_round_id = str(changes.get("round_id") or changes.get("id") or "").strip()
    return not observed_round_id or observed_round_id == round_id


def extract_changed_files(changes: dict[str, Any], round_id: str | None = None) -> list[str]:
    if round_id and not observer_round_id_matches(changes, round_id):
        return []
    task_changed_files = changes.get("task_changed_files")
    if isinstance(task_changed_files, list):
        return sorted(dict.fromkeys(str(item) for item in task_changed_files if str(item).strip()))
    candidates = [
        changes.get("files_changed"),
        changes.get("changed_files"),
        changes.get("changed_paths"),
        changes.get("modified_files"),
    ]
    found: list[str] = []
    for candidate in candidates:
        if not candidate:
            continue
        if isinstance(candidate, list):
            for item in candidate:
                if isinstance(item, dict):
                    path = item.get("path") or item.get("file") or item.get("filename")
                    if path:
                        found.append(str(path))
                else:
                    found.append(str(item))
        else:
            found.append(str(candidate))
    return sorted(dict.fromkeys(found))


def path_matches_rule(path: str, rule: str) -> bool:
    normalized_path = normalize_path(path)
    normalized_rule = normalize_path(rule)
    if not normalized_rule:
        return False
    if "*" in normalized_rule or "?" in normalized_rule:
        return fnmatch.fnmatch(normalized_path, normalized_rule)
    if normalized_rule.endswith("/"):
        return normalized_path.startswith(normalized_rule)
    return normalized_path == normalized_rule


def path_allowed(path: str, allowed_scope: list[str]) -> bool:
    return any(path_matches_rule(path, rule) for rule in allowed_scope)


def path_forbidden(path: str, forbidden_scope: list[str]) -> bool:
    return any(path_matches_rule(path, rule) for rule in forbidden_scope)


def scan_codex_scope(
    round_id: str,
    observer_path: str | Path = DEFAULT_OBSERVER_PATH,
    codex_task_root: str | Path = DEFAULT_CODEX_TASK_ROOT,
    output_dir: str | Path = DEFAULT_VERIFICATION_DIR,
    results_root: str | Path = DEFAULT_RESULTS_ROOT,
) -> dict[str, Any]:
    observer_path = resolve_workspace_path(observer_path)
    codex_task_root = resolve_workspace_path(codex_task_root)
    output_dir = resolve_workspace_path(output_dir)
    results_root = resolve_workspace_path(results_root)
    task_dir = codex_task_root / round_id
    allowed_path = task_dir / "CODEX_ALLOWED_SCOPE.md"
    forbidden_path = task_dir / "CODEX_FORBIDDEN_SCOPE.md"
    round_observer_path = task_dir / "codex_output" / "OBSERVER_FILE_CHANGES.json"
    if round_observer_path.exists():
        observer_path = round_observer_path

    changes = read_json(observer_path)
    observer_round_matches = observer_round_id_matches(changes, round_id)
    observer_has_task_changed_files = isinstance(changes.get("task_changed_files"), list)
    changed_files = extract_changed_files(changes, round_id=round_id)
    raw_changed_files = changes.get("raw_changed_files")
    if not isinstance(raw_changed_files, list):
        raw_changed_files = extract_changed_files({**changes, "task_changed_files": None}, round_id=round_id)
    workbench_runtime_files = changes.get("workbench_runtime_files")
    if not isinstance(workbench_runtime_files, list):
        workbench_runtime_files = []
    external_workspace_changes = changes.get("external_workspace_changes")
    if not isinstance(external_workspace_changes, list):
        external_workspace_changes = []
    if not changed_files and (not observer_has_task_changed_files or not raw_changed_files):
        result_files = read_json(results_root / round_id / "RESULT.json")
        fallback_files = result_files.get("files_changed")
        if isinstance(fallback_files, list):
            changed_files = sorted(dict.fromkeys(str(item) for item in fallback_files if str(item).strip()))
    allowed_scope = parse_allowed_modify_scope(read_text(allowed_path))
    forbidden_scope = parse_forbidden_scope(read_text(forbidden_path))
    out_of_scope = [path for path in changed_files if not path_allowed(path, allowed_scope)]
    forbidden_changes = [path for path in changed_files if path_forbidden(path, forbidden_scope)]

    checks = {
        "observer_exists": observer_path.exists(),
        "observer_round_matches": observer_round_matches,
        "allowed_scope_exists": allowed_path.exists(),
        "forbidden_scope_exists": forbidden_path.exists(),
        "changed_files_found": bool(changed_files),
        "all_changes_within_allowed_scope": not out_of_scope,
        "forbidden_scope_clean": not forbidden_changes,
    }
    passed = all(checks.values())
    reasons: list[str] = []
    if not checks["observer_exists"]:
        reasons.append("LATEST_FILE_CHANGES.json is missing.")
    if checks["observer_exists"] and not checks["observer_round_matches"]:
        observed_round_id = str(changes.get("round_id") or changes.get("id") or "")
        reasons.append(f"LATEST_FILE_CHANGES.json belongs to a different round: {observed_round_id}.")
    if not checks["allowed_scope_exists"]:
        reasons.append("CODEX_ALLOWED_SCOPE.md is missing.")
    if not checks["forbidden_scope_exists"]:
        reasons.append("CODEX_FORBIDDEN_SCOPE.md is missing.")
    if not checks["changed_files_found"]:
        reasons.append("No changed files were found in observer output.")
    if out_of_scope:
        reasons.append("Changed files outside allowed scope: " + ", ".join(out_of_scope))
    if forbidden_changes:
        reasons.append("Changed files touched forbidden scope: " + ", ".join(forbidden_changes))
    warnings: list[str] = []
    if external_workspace_changes:
        warnings.append(
            "External workspace changes detected during round; not counted as Codex task scope drift: "
            + ", ".join(str(path) for path in external_workspace_changes)
        )

    result = {
        "round_id": round_id,
        "status": "passed" if passed else "failed",
        "passed": passed,
        "checks": checks,
        "changed_files": changed_files,
        "task_changed_files": changed_files,
        "raw_changed_files": raw_changed_files,
        "workbench_runtime_files": workbench_runtime_files,
        "external_workspace_changes": external_workspace_changes,
        "allowed_scope": allowed_scope,
        "forbidden_scope": forbidden_scope,
        "out_of_scope_changes": out_of_scope,
        "forbidden_changes": forbidden_changes,
        "paths": {
            "observer": str(observer_path),
            "allowed_scope": str(allowed_path),
            "forbidden_scope": str(forbidden_path),
            "output": str(output_dir / "SCOPE_CHECK.json"),
        },
        "scanned_at": now(),
    }
    if reasons:
        result["reasons"] = reasons
    if warnings:
        result["warnings"] = warnings
    write_json(output_dir / "SCOPE_CHECK.json", result)
    write_json(results_root / round_id / "SCOPE_CHECK.json", result)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Scan Codex file changes against allowed and forbidden scope.")
    parser.add_argument("--round-id", required=True)
    parser.add_argument("--observer-path", default=str(DEFAULT_OBSERVER_PATH))
    parser.add_argument("--codex-task-root", default=str(DEFAULT_CODEX_TASK_ROOT))
    parser.add_argument("--output-dir", default=str(DEFAULT_VERIFICATION_DIR))
    parser.add_argument("--results-root", default=str(DEFAULT_RESULTS_ROOT))
    args = parser.parse_args()

    result = scan_codex_scope(
        round_id=args.round_id,
        observer_path=args.observer_path,
        codex_task_root=args.codex_task_root,
        output_dir=args.output_dir,
        results_root=args.results_root,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
