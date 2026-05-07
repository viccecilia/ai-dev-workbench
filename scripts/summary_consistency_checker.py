from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RESULTS_ROOT = ROOT / "runtime" / "results"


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
    except json.JSONDecodeError as exc:
        return {"_read_error": str(exc)}
    return data if isinstance(data, dict) else {"value": data}


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def normalize_text(value: str) -> str:
    return value.replace("\\", "/").lower()


def path_mentioned(path: str, text: str) -> bool:
    normalized_path = normalize_text(path)
    normalized_text = normalize_text(text)
    filename = Path(normalized_path).name
    return normalized_path in normalized_text or bool(filename and filename in normalized_text)


def extract_paths_from_patch_summary(text: str) -> list[str]:
    candidates = re.findall(r"[\w./\\-]+\.[A-Za-z0-9_]+", text)
    ignored = {"md", "json", "txt", "py"}
    paths: list[str] = []
    for candidate in candidates:
        normalized = candidate.strip("`.,;:)")
        suffix = Path(normalized).suffix.lstrip(".").lower()
        if suffix and suffix not in ignored:
            paths.append(normalized)
        elif "/" in normalized or "\\" in normalized:
            paths.append(normalized)
    return sorted(dict.fromkeys(paths))


def status_consistent(result: dict[str, Any], summary_text: str) -> bool:
    normalized = normalize_text(summary_text)
    status = str(result.get("status") or "").strip().lower()
    declared_completion = bool(result.get("declared_completion"))
    if declared_completion and any(
        token in normalized
        for token in ["declared completion: `false`", "not completed", "status: blocked", "status: failed"]
    ):
        return False
    if not declared_completion and any(token in normalized for token in ["declared completion: `true`", "completed", "success", "passed"]):
        return False
    if status in {"blocked", "failed", "error"} and any(token in normalized for token in ["success", "passed", "completed"]):
        return False
    if status in {"collected", "success", "passed"} and any(token in normalized for token in ["blocked", "failed", "not completed"]):
        return False
    return True


def check_summary_consistency(
    round_id: str,
    results_root: str | Path = DEFAULT_RESULTS_ROOT,
    output_path: str | Path | None = None,
) -> dict[str, Any]:
    results_root = resolve_workspace_path(results_root)
    archive_dir = results_root / round_id
    output_path = resolve_workspace_path(output_path) if output_path else archive_dir / "SUMMARY_CONSISTENCY_CHECK.json"
    result_path = archive_dir / "RESULT.json"
    patch_path = archive_dir / "PATCH_SUMMARY.md"
    summary_path = archive_dir / "ROUND_SUMMARY.md"
    result = read_json(result_path)
    patch_text = read_text(patch_path)
    summary_text = read_text(summary_path)

    files_changed = result.get("files_changed") if isinstance(result.get("files_changed"), list) else []
    patch_paths = extract_paths_from_patch_summary(patch_text)
    missing_result_files = [path for path in files_changed if not path_mentioned(str(path), summary_text) and not path_mentioned(str(path), patch_text)]
    missing_patch_paths = [path for path in patch_paths if not path_mentioned(path, summary_text)]
    checks = {
        "result_exists": result_path.exists(),
        "patch_summary_exists": patch_path.exists(),
        "round_summary_exists": summary_path.exists(),
        "result_files_mentioned": not missing_result_files,
        "patch_changes_mentioned_in_round_summary": not missing_patch_paths,
        "status_consistent": status_consistent(result, summary_text),
    }
    reasons: list[str] = []
    if not checks["result_exists"]:
        reasons.append("RESULT.json is missing.")
    if not checks["patch_summary_exists"]:
        reasons.append("PATCH_SUMMARY.md is missing.")
    if not checks["round_summary_exists"]:
        reasons.append("ROUND_SUMMARY.md is missing.")
    if missing_result_files:
        reasons.append("RESULT.json files_changed not mentioned in summaries: " + ", ".join(str(item) for item in missing_result_files))
    if missing_patch_paths:
        reasons.append("PATCH_SUMMARY.md paths not mentioned in ROUND_SUMMARY.md: " + ", ".join(missing_patch_paths))
    if not checks["status_consistent"]:
        reasons.append("RESULT.json status or declared_completion conflicts with ROUND_SUMMARY.md.")
    passed = all(checks.values())
    output = {
        "round_id": round_id,
        "status": "passed" if passed else "failed",
        "passed": passed,
        "checks": checks,
        "missing_result_files": missing_result_files,
        "missing_patch_paths": missing_patch_paths,
        "paths": {
            "result": str(result_path),
            "patch_summary": str(patch_path),
            "round_summary": str(summary_path),
            "output": str(output_path),
        },
    }
    if reasons:
        output["reasons"] = reasons
    write_json(output_path, output)
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description="Check consistency between RESULT.json, PATCH_SUMMARY.md, and ROUND_SUMMARY.md.")
    parser.add_argument("--round-id", required=True)
    parser.add_argument("--results-root", default=str(DEFAULT_RESULTS_ROOT))
    parser.add_argument("--output-path")
    args = parser.parse_args()

    result = check_summary_consistency(
        round_id=args.round_id,
        results_root=args.results_root,
        output_path=args.output_path,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
