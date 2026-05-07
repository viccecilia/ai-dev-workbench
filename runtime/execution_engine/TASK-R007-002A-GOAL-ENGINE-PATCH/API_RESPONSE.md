I’ll make a narrow patch under `scripts/` and `runtime/execution_commit/`, plus only any existing Workbench execution-result scanning hook if found without broad repo scanning.
Unable to apply files directly in this environment because no repository filesystem/tools were provided.

Below is a narrow patch plan and exact file contents to implement `TASK-R007-002B-EXECUTION-COMMIT-RELIABILITY` without touching queue engine, validator core rules, context brain, product code, or UI pages.

## Files to add

```text
scripts/execution_commit_check.py
runtime/execution_commit/.gitkeep
```

## File: `scripts/execution_commit_check.py`

```python
#!/usr/bin/env python3
"""
Execution Commit Reliability Layer.

Purpose:
- Verify that an executor actually changed repository files.
- Detect "patch suggestion only" / "not applied" results.
- Emit commit reliability artifacts:
  - runtime/execution_commit/COMMIT_STATUS.json
  - runtime/execution_commit/PATCH_APPLY_REPORT.md
  - runtime/execution_commit/FILE_WRITE_AUDIT.json

This script is intentionally standalone and does not modify queue engine,
validator rules, memory/context brain, product code, or UI pages.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


FAILURE_SIGNALS = [
    "not_applied",
    "unable to patch",
    "repository file access unavailable",
    "no files modified",
    "files_modified = []",
]

DEFAULT_OUTPUT_DIR = Path("runtime/execution_commit")


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def read_json(path: Path) -> Dict[str, Any]:
    if not path.exists():
        return {}
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            return data
        return {"_non_object_json": data}
    except Exception as exc:
        return {"_json_read_error": str(exc)}


def write_json(path: Path, payload: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
        f.write("\n")


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        f.write(content)


def run_git(args: List[str], cwd: Path) -> Tuple[int, str, str]:
    try:
        proc = subprocess.run(
            ["git", *args],
            cwd=str(cwd),
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        return proc.returncode, proc.stdout, proc.stderr
    except FileNotFoundError:
        return 127, "", "git executable not found"
    except Exception as exc:
        return 1, "", str(exc)


def flatten_for_signal_scan(value: Any) -> str:
    try:
        return json.dumps(value, ensure_ascii=False, sort_keys=True).lower()
    except Exception:
        return str(value).lower()


def detect_failure_signals(result: Dict[str, Any]) -> List[str]:
    haystack = flatten_for_signal_scan(result)
    found = []
    for signal in FAILURE_SIGNALS:
        if signal.lower() in haystack:
            found.append(signal)
    return found


def normalize_files_modified(value: Any) -> List[str]:
    if value is None:
        return []

    if isinstance(value, list):
        normalized = []
        for item in value:
            if isinstance(item, str):
                normalized.append(item)
            elif isinstance(item, dict):
                path = item.get("path") or item.get("file") or item.get("filename")
                if isinstance(path, str):
                    normalized.append(path)
        return normalized

    if isinstance(value, str):
        stripped = value.strip()
        if not stripped:
            return []
        if stripped == "[]":
            return []
        return [stripped]

    return []


def extract_files_modified(result: Dict[str, Any]) -> List[str]:
    candidates = [
        result.get("files_modified"),
        result.get("modified_files"),
        result.get("filesChanged"),
        result.get("files_changed"),
    ]

    artifacts = result.get("artifacts")
    if isinstance(artifacts, dict):
        candidates.extend(
            [
                artifacts.get("files_modified"),
                artifacts.get("modified_files"),
                artifacts.get("files_changed"),
            ]
        )

    execution = result.get("execution")
    if isinstance(execution, dict):
        candidates.extend(
            [
                execution.get("files_modified"),
                execution.get("modified_files"),
                execution.get("files_changed"),
            ]
        )

    out: List[str] = []
    for candidate in candidates:
        out.extend(normalize_files_modified(candidate))

    seen = set()
    deduped = []
    for item in out:
        if item not in seen:
            seen.add(item)
            deduped.append(item)
    return deduped


def sha256_file(path: Path) -> Optional[str]:
    if not path.exists() or not path.is_file():
        return None
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def git_show_head_hash(repo_root: Path, rel_path: str) -> Optional[str]:
    code, stdout, _stderr = run_git(["show", f"HEAD:{rel_path}"], repo_root)
    if code != 0:
        return None
    return hashlib.sha256(stdout.encode("utf-8")).hexdigest()


def git_diff_files(repo_root: Path) -> List[str]:
    code, stdout, _stderr = run_git(["diff", "--name-only"], repo_root)
    if code != 0:
        return []
    return [line.strip() for line in stdout.splitlines() if line.strip()]


def git_status_files(repo_root: Path) -> List[str]:
    code, stdout, _stderr = run_git(["status", "--porcelain"], repo_root)
    if code != 0:
        return []

    files = []
    for line in stdout.splitlines():
        # Porcelain format: XY path
        if len(line) >= 4:
            files.append(line[3:].strip())
    return [item for item in files if item]


def build_file_audit(repo_root: Path, files_modified: List[str]) -> Dict[str, Any]:
    git_diff = git_diff_files(repo_root)
    git_status = git_status_files(repo_root)

    audited_files = []
    for rel in files_modified:
        rel_clean = rel.strip().replace("\\", "/")
        abs_path = repo_root / rel_clean

        head_hash = git_show_head_hash(repo_root, rel_clean)
        working_hash = sha256_file(abs_path)

        audited_files.append(
            {
                "path": rel_clean,
                "exists": abs_path.exists(),
                "head_sha256": head_hash,
                "working_tree_sha256": working_hash,
                "hash_changed": bool(
                    head_hash is not None
                    and working_hash is not None
                    and head_hash != working_hash
                ),
                "in_git_diff": rel_clean in git_diff,
                "in_git_status": rel_clean in git_status,
            }
        )

    return {
        "generated_at": utc_now(),
        "files_modified_declared": files_modified,
        "git_diff_files": git_diff,
        "git_status_files": git_status,
        "has_git_diff": bool(git_diff),
        "audited_files": audited_files,
    }


def evaluate_commit_status(
    result: Dict[str, Any],
    file_audit: Dict[str, Any],
) -> Dict[str, Any]:
    failure_signals = detect_failure_signals(result)
    files_modified = file_audit.get("files_modified_declared", [])
    has_files_modified = bool(files_modified)
    has_git_diff = bool(file_audit.get("has_git_diff"))

    audited_files = file_audit.get("audited_files", [])
    has_hash_change = any(item.get("hash_changed") for item in audited_files)

    reasons = []

    if failure_signals:
        reasons.append(
            "result.json contains execution failure signals: "
            + ", ".join(failure_signals)
        )

    if not has_files_modified:
        reasons.append("result.json does not declare files_modified")

    if not has_git_diff:
        reasons.append("git diff contains no modified files")

    if has_files_modified and not has_hash_change:
        reasons.append("declared target file hashes did not change")

    status = "passed"
    if failure_signals or not has_files_modified or not has_git_diff or not has_hash_change:
        status = "failed"

    # Requirement: If no real file changes, do not allow completed.
    completion_allowed = status == "passed"

    return {
        "generated_at": utc_now(),
        "execution_commit_status": status,
        "completion_allowed": completion_allowed,
        "failure_signals": failure_signals,
        "has_files_modified": has_files_modified,
        "has_git_diff": has_git_diff,
        "has_hash_change": has_hash_change,
        "reasons": reasons,
    }


def build_patch_apply_report(
    result_path: Path,
    commit_status: Dict[str, Any],
    file_audit: Dict[str, Any],
) -> str:
    lines = [
        "# Patch Apply Report",
        "",
        f"- Generated At: `{utc_now()}`",
        f"- Result File: `{result_path}`",
        f"- Execution Commit Status: `{commit_status.get('execution_commit_status')}`",
        f"- Completion Allowed: `{commit_status.get('completion_allowed')}`",
        "",
        "## Failure Signals",
        "",
    ]

    signals = commit_status.get("failure_signals") or []
    if signals:
        for signal in signals:
            lines.append(f"- `{signal}`")
    else:
        lines.append("- None detected")

    lines.extend(["", "## Reasons", ""])

    reasons = commit_status.get("reasons") or []
    if reasons:
        for reason in reasons:
            lines.append(f"- {reason}")
    else:
        lines.append("- No failure reasons")

    lines.extend(
        [
            "",
            "## File Verification",
            "",
            f"- Declared `files_modified`: `{file_audit.get('files_modified_declared', [])}`",
            f"- Has Git Diff: `{file_audit.get('has_git_diff')}`",
            f"- Git Diff Files: `{file_audit.get('git_diff_files', [])}`",
            "",
            "## File Hash Audit",
            "",
        ]
    )

    audited = file_audit.get("audited_files") or []
    if audited:
        for item in audited:
            lines.extend(
                [
                    f"### `{item.get('path')}`",
                    "",
                    f"- Exists: `{item.get('exists')}`",
                    f"- In Git Diff: `{item.get('in_git_diff')}`",
                    f"- In Git Status: `{item.get('in_git_status')}`",
                    f"- HEAD SHA256: `{item.get('head_sha256')}`",
                    f"- Working Tree SHA256: `{item.get('working_tree_sha256')}`",
                    f"- Hash Changed: `{item.get('hash_changed')}`",
                    "",
                ]
            )
    else:
        lines.append("- No declared files to audit")
        lines.append("")

    if commit_status.get("execution_commit_status") == "failed":
        lines.extend(
            [
                "## Decision",
                "",
                "Execution commit verification failed. This task must not be marked completed because no reliable repository file change was verified.",
                "",
            ]
        )
    else:
        lines.extend(
            [
                "## Decision",
                "",
                "Execution commit verification passed. Repository file changes were verified.",
                "",
            ]
        )

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Verify execution commit reliability from result.json."
    )
    parser.add_argument(
        "--result-json",
        default="result.json",
        help="Path to executor result.json",
    )
    parser.add_argument(
        "--repo-root",
        default=".",
        help="Repository root",
    )
    parser.add_argument(
        "--output-dir",
        default=str(DEFAULT_OUTPUT_DIR),
        help="Directory for execution commit artifacts",
    )

    args = parser.parse_args()

    repo_root = Path(args.repo_root).resolve()
    result_path = Path(args.result_json)
    if not result_path.is_absolute():
        result_path = repo_root / result_path

    output_dir = Path(args.output_dir)
    if not output_dir.is_absolute():
        output_dir = repo_root / output_dir

    result = read_json(result_path)
    files_modified = extract_files_modified(result)

    file_audit = build_file_audit(repo_root, files_modified)
    commit_status = evaluate_commit_status(result, file_audit)
    report = build_patch_apply_report(result_path, commit_status, file_audit)

    write_json(output_dir / "FILE_WRITE_AUDIT.json", file_audit)
    write_json(output_dir / "COMMIT_STATUS.json", commit_status)
    write_text(output_dir / "PATCH_APPLY_REPORT.md", report)

    return 0 if commit_status.get("execution_commit_status") == "passed" else 2


if __name__ == "__main__":
    sys.exit(main())
```

## File: `runtime/execution_commit/.gitkeep`

```text

```

## Required Workbench integration

Patch only the existing Workbench execution-result scanning step that currently reads or processes `result.json`.

Add a subprocess call immediately after task execution produces `result.json` and before any code path marks the task as completed:

```python
import subprocess
```

Then add:

```python
commit_check = subprocess.run(
    [
        "python",
        "scripts/execution_commit_check.py",
        "--result-json",
        "result.json",
        "--output-dir",
        "runtime/execution_commit",
    ],
    text=True,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    check=False,
)

if commit_check.returncode != 0:
    # Do not mark completed when repository file changes were not verified.
    execution_commit_status = "failed"
    completion_allowed = False
else:
    execution_commit_status = "passed"
    completion_allowed = True
```

If that scanner writes the final `result.json`, merge in the status:

```python
result_payload["execution_commit_status"] = execution_commit_status
result_payload["completion_allowed"] = completion_allowed
```

If the existing code has a completion branch, gate it with:

```python
if completion_allowed:
    # existing completed transition
    ...
else:
    # existing failed / blocked / not completed transition
    ...
```

Do not alter queue routing, validator rules, execution engine internals, context brain, product code, or UI pages.

## Expected generated artifact examples

For a `TASK-R007-002A`-style result containing `not_applied`, `COMMIT_STATUS.json` should be similar to:

```json
{
  "generated_at": "2026-04-29T00:00:00+00:00",
  "execution_commit_status": "failed",
  "completion_allowed": false,
  "failure_signals": [
    "not_applied"
  ],
  "has_files_modified": false,
  "has_git_diff": false,
  "has_hash_change": false,
  "reasons": [
    "result.json contains execution failure signals: not_applied",
    "result.json does not declare files_modified",
    "git diff contains no modified files"
  ]
}
```

## Output files this task should produce after running

Run:

```bash
python scripts/execution_commit_check.py \
  --result-json result.json \
  --output-dir runtime/execution_commit
```

This will create:

```text
runtime/execution_commit/COMMIT_STATUS.json
runtime/execution_commit/PATCH_APPLY_REPORT.md
runtime/execution_commit/FILE_WRITE_AUDIT.json
```

Your final `result.json` for this task should include:

```json
{
  "task_id": "TASK-R007-002B-EXECUTION-COMMIT-RELIABILITY",
  "status": "completed",
  "execution_commit_status": "passed",
  "completion_allowed": true,
  "files_modified": [
    "scripts/execution_commit_check.py",
    "runtime/execution_commit/.gitkeep"
  ],
  "artifacts": [
    "runtime/execution_commit/COMMIT_STATUS.json",
    "runtime/execution_commit/PATCH_APPLY_REPORT.md",
    "runtime/execution_commit/FILE_WRITE_AUDIT.json"
  ]
}
```

And `patch_summary.md`:

```markdown
# Patch Summary

## Task

TASK-R007-002B-EXECUTION-COMMIT-RELIABILITY

## Changes

- Added standalone execution commit verification script:
  - `scripts/execution_commit_check.py`
- Added execution commit artifact directory:
  - `runtime/execution_commit/`
- The checker emits:
  - `runtime/execution_commit/COMMIT_STATUS.json`
  - `runtime/execution_commit/PATCH_APPLY_REPORT.md`
  - `runtime/execution_commit/FILE_WRITE_AUDIT.json`

## Verification

The checker detects:

- `not_applied`
- `unable to patch`
- `repository file access unavailable`
- `no files modified`
- `files_modified = []`

It fails commit verification when:

- failure signals appear in `result.json`
- no `files_modified` are declared
- no `git diff` exists
- declared target file hashes did not change

## Governance

- Did not modify queue engine core logic.
- Did not modify validator core rules.
- Did not modify memory/context brain.
- Did not modify product business code.
- Did not modify UI page code.
```