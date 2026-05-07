# scripts/codex_execution_artifact_service.py
# R002-5 Codex Execution Artifact Standardization Layer
#
# Goal:
#   Normalize Codex execution outputs into:
#       runtime/results/{task}/result.json
#       runtime/results/{task}/patch.diff
#       runtime/results/{task}/logs.txt
#       runtime/results/{task}/verification.json
#
# This service does NOT execute Codex.
# It standardizes / creates / validates the execution artifact contract
# so downstream Reviewer, Archive, Retry, and Capability Review layers have
# a stable input path.

from __future__ import annotations

import argparse
import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional


ROOT = Path(__file__).resolve().parents[1]

DEFAULT_RESULT_DIR = ROOT / "runtime" / "results"
DEFAULT_SEARCH_DIRS = [
    ROOT / "runtime",
    ROOT / "worktrees",
    ROOT / "memory",
]


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _safe_mkdir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def _read_json(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def _write_json(path: Path, data: Dict[str, Any]) -> None:
    _safe_mkdir(path.parent)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def _write_text(path: Path, text: str) -> None:
    _safe_mkdir(path.parent)
    path.write_text(text, encoding="utf-8")


def _copy_if_exists(src: Optional[Path], dst: Path) -> bool:
    if not src:
        return False
    src = Path(src)
    if src.exists() and src.is_file():
        _safe_mkdir(dst.parent)
        shutil.copy2(src, dst)
        return True
    return False


def find_result_json(task: str) -> Optional[Path]:
    """
    Search for an existing Codex result.json related to this task.
    This keeps the bridge compatible with different older layouts.
    """
    candidate_names = {"result.json", "codex_result.json", "execution_result.json"}

    for search_dir in DEFAULT_SEARCH_DIRS:
        if not search_dir.exists():
            continue

        # Prefer paths containing task id.
        task_paths = []
        for p in search_dir.rglob("*.json"):
            if p.name in candidate_names and task in str(p):
                task_paths.append(p)

        if task_paths:
            # Most recent file wins.
            task_paths.sort(key=lambda p: p.stat().st_mtime, reverse=True)
            return task_paths[0]

    return None


def normalize_result_payload(task: str, source_result: Optional[Path], mode: str) -> Dict[str, Any]:
    """
    Create a stable result.json payload.
    If source_result exists, preserve it under raw_result.
    If not, create a pending placeholder contract.
    """
    if source_result and source_result.exists():
        try:
            raw = _read_json(source_result)
        except Exception as exc:
            raw = {
                "read_error": str(exc),
                "source_result_path": str(source_result),
            }

        status = raw.get("status") or raw.get("result_status") or raw.get("execution_status") or "unknown"
        summary = raw.get("summary") or raw.get("message") or "Imported existing Codex result artifact."
        return {
            "schema_version": "r002_5",
            "task": task,
            "artifact_status": "normalized_from_source",
            "execution_status": status,
            "summary": summary,
            "normalized_at": _now(),
            "source_result_path": str(source_result),
            "raw_result": raw,
            "next_step": "run codex_result_review_bridge against this normalized result.json",
        }

    return {
        "schema_version": "r002_5",
        "task": task,
        "artifact_status": "placeholder_created",
        "execution_status": "pending_codex_execution",
        "summary": "No existing Codex result.json was found. This placeholder establishes the standard artifact contract.",
        "normalized_at": _now(),
        "source_result_path": None,
        "raw_result": None,
        "required_codex_output_contract": {
            "result_json": f"runtime/results/{task}/result.json",
            "patch_diff": f"runtime/results/{task}/patch.diff",
            "logs": f"runtime/results/{task}/logs.txt",
            "verification": f"runtime/results/{task}/verification.json",
        },
        "next_step": "Run Codex or executor, then overwrite/update this result.json with actual execution details.",
    }


def build_verification(task: str, result_payload: Dict[str, Any]) -> Dict[str, Any]:
    status = result_payload.get("artifact_status")
    execution_status = result_payload.get("execution_status")

    passed = status in {"normalized_from_source", "placeholder_created"} and bool(result_payload.get("task"))

    return {
        "schema_version": "r002_5",
        "task": task,
        "checked_at": _now(),
        "artifact_contract_exists": passed,
        "result_json_exists": True,
        "execution_status": execution_status,
        "review_ready": status == "normalized_from_source",
        "codex_execution_needed": status == "placeholder_created",
        "recommendation": "review_result" if status == "normalized_from_source" else "execute_codex_then_review",
    }


def standardize_artifacts(
    task: str,
    result_path: Optional[str] = None,
    patch_path: Optional[str] = None,
    logs_path: Optional[str] = None,
    verification_path: Optional[str] = None,
    mode: str = "auto",
) -> Dict[str, Any]:
    target_dir = DEFAULT_RESULT_DIR / task
    _safe_mkdir(target_dir)

    source_result = Path(result_path) if result_path else find_result_json(task)

    result_payload = normalize_result_payload(task, source_result, mode)
    result_target = target_dir / "result.json"
    _write_json(result_target, result_payload)

    patch_target = target_dir / "patch.diff"
    if not _copy_if_exists(Path(patch_path) if patch_path else None, patch_target):
        if not patch_target.exists():
            _write_text(
                patch_target,
                "# patch.diff\n# No patch artifact has been provided yet.\n",
            )

    logs_target = target_dir / "logs.txt"
    if not _copy_if_exists(Path(logs_path) if logs_path else None, logs_target):
        if not logs_target.exists():
            _write_text(
                logs_target,
                f"[{_now()}] Artifact standardization completed for {task}.\n"
                f"source_result={source_result}\n"
                f"status={result_payload.get('artifact_status')}\n",
            )

    verification_payload = build_verification(task, result_payload)
    verification_target = target_dir / "verification.json"
    if verification_path and Path(verification_path).exists():
        _copy_if_exists(Path(verification_path), verification_target)
    else:
        _write_json(verification_target, verification_payload)

    report = {
        "schema_version": "r002_5",
        "round": "R002",
        "task": task,
        "status": "artifact_contract_ready",
        "result_json": str(result_target),
        "patch_diff": str(patch_target),
        "logs": str(logs_target),
        "verification": str(verification_target),
        "source_result": str(source_result) if source_result else None,
        "review_ready": verification_payload["review_ready"],
        "recommendation": verification_payload["recommendation"],
    }

    report_target = target_dir / "ARTIFACT_STANDARDIZATION_REPORT.json"
    _write_json(report_target, report)

    md = f"""# Codex Execution Artifact Standardization Report

## Round

R002-5

## Task

`{task}`

## Status

`{report["status"]}`

## Files

- result.json: `{report["result_json"]}`
- patch.diff: `{report["patch_diff"]}`
- logs.txt: `{report["logs"]}`
- verification.json: `{report["verification"]}`

## Source Result

`{report["source_result"]}`

## Review Ready

`{report["review_ready"]}`

## Recommendation

`{report["recommendation"]}`

## Meaning

This layer establishes a stable execution artifact contract:

```text
runtime/results/{{task}}/
├── result.json
├── patch.diff
├── logs.txt
└── verification.json
```

Downstream services should read from this path instead of guessing where Codex placed outputs.
"""
    _write_text(target_dir / "ARTIFACT_STANDARDIZATION_REPORT.md", md)

    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", required=True)
    parser.add_argument("--result-path", default=None)
    parser.add_argument("--patch-path", default=None)
    parser.add_argument("--logs-path", default=None)
    parser.add_argument("--verification-path", default=None)
    parser.add_argument("--mode", default="auto", choices=["auto", "import", "placeholder"])
    args = parser.parse_args()

    report = standardize_artifacts(
        task=args.task,
        result_path=args.result_path,
        patch_path=args.patch_path,
        logs_path=args.logs_path,
        verification_path=args.verification_path,
        mode=args.mode,
    )

    print("========== CODEX EXECUTION ARTIFACT STANDARDIZATION COMPLETE ==========")
    print(f"[ROUND] R002")
    print(f"[TASK] {args.task}")
    print(f"[STATUS] {report['status']}")
    print(f"[REVIEW_READY] {report['review_ready']}")
    print(f"[RECOMMENDATION] {report['recommendation']}")
    print(f"[OK] result_json: {report['result_json']}")
    print(f"[OK] patch_diff: {report['patch_diff']}")
    print(f"[OK] logs: {report['logs']}")
    print(f"[OK] verification: {report['verification']}")


if __name__ == "__main__":
    main()
