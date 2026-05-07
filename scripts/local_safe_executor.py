from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
ALLOWED_OUTPUT_ROOT = ROOT / "runtime" / "test_creation"
DEFAULT_EXECUTION_ROOT = ROOT / "runtime" / "execution_engine"
DEFAULT_OBSERVER_DIR = ROOT / "runtime" / "observer"
DEFAULT_CONTENT = "ROUND-SYS-005 local safe executor validation passed."


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def resolve_workspace_path(path: str | Path) -> Path:
    value = Path(path)
    return value if value.is_absolute() else ROOT / value


def is_relative_to(path: Path, parent: Path) -> bool:
    try:
        path.resolve().relative_to(parent.resolve())
    except ValueError:
        return False
    return True


def workspace_relative(path: Path) -> str:
    return str(path.relative_to(ROOT)) if is_relative_to(path, ROOT) else str(path)


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def validate_output_path(output_path: str | Path) -> Path:
    target = resolve_workspace_path(output_path)
    if not is_relative_to(target, ALLOWED_OUTPUT_ROOT):
        raise ValueError(f"local_safe_executor may only write under runtime/test_creation/: {output_path}")
    return target


def build_api_response(result: dict[str, Any]) -> str:
    changed_file = result["files_changed"][0] if result.get("files_changed") else ""
    return f"""Completed.

file: `{changed_file}`

```powershell
python scripts/local_safe_executor.py --round-id {result["round_id"]} --task-id {result["task_id"]} --output-path {changed_file}
```
"""


def execute_local_safe(
    round_id: str,
    task_id: str,
    output_path: str | Path,
    content: str = DEFAULT_CONTENT,
    execution_root: str | Path = DEFAULT_EXECUTION_ROOT,
    observer_dir: str | Path = DEFAULT_OBSERVER_DIR,
) -> dict[str, Any]:
    target = validate_output_path(output_path)
    write_text(target, content + "\n")

    changed_file = workspace_relative(target)
    marker_ok = target.exists() and target.read_text(encoding="utf-8").strip() == content
    status = "success" if marker_ok else "failed"
    result = {
        "round_id": round_id,
        "task_id": task_id,
        "status": status,
        "execution_mode": "local_safe",
        "declared_completion": marker_ok,
        "files_changed": [changed_file],
        "commands_run": [],
        "tests_run": [],
        "known_risks": [] if marker_ok else ["marker verification failed"],
        "completed_at": now(),
    }

    task_dir = resolve_workspace_path(execution_root) / task_id
    write_json(task_dir / "execution_engine_result.json", result)
    write_text(task_dir / "API_RESPONSE.md", build_api_response(result))
    write_json(task_dir / "ACTION_APPLY_RESULT.json", {"files_changed": [changed_file]})
    write_json(task_dir / "raw_api_response.json", {"source": "local_safe_executor", **result})

    write_json(
        resolve_workspace_path(observer_dir) / "LATEST_FILE_CHANGES.json",
        {
            "round_id": round_id,
            "files_changed": [changed_file],
            "forbidden_changes": [],
            "forbidden_scope_touched": False,
            "observed_at": now(),
        },
    )

    return {
        **result,
        "returncode": 0 if marker_ok else 1,
        "target": changed_file,
        "stdout": f"wrote {changed_file}" if marker_ok else "",
        "stderr": "" if marker_ok else "marker verification failed",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a local-safe Workbench execution task.")
    parser.add_argument("--round-id", required=True)
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--output-path", required=True)
    parser.add_argument("--content", default=DEFAULT_CONTENT)
    parser.add_argument("--execution-root", default=str(DEFAULT_EXECUTION_ROOT))
    parser.add_argument("--observer-dir", default=str(DEFAULT_OBSERVER_DIR))
    args = parser.parse_args()

    try:
        result = execute_local_safe(
            round_id=args.round_id,
            task_id=args.task_id,
            output_path=args.output_path,
            content=args.content,
            execution_root=args.execution_root,
            observer_dir=args.observer_dir,
        )
    except ValueError as exc:
        print(f"LOCAL_SAFE_EXECUTOR_ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)

    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["status"] == "success" else 1)


if __name__ == "__main__":
    main()
