from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

DEFAULT_EXECUTION_ROOT = ROOT / "runtime" / "execution_engine"
DEFAULT_RESULTS_ROOT = ROOT / "runtime" / "results"


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _resolve_path(path: str | Path) -> Path:
    value = Path(path)
    return value if value.is_absolute() else ROOT / value


def _read_text(path: Path) -> str:
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


def _read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {"_read_error": f"Invalid JSON: {path}"}
    return data if isinstance(data, dict) else {"value": data}


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def _existing_artifacts(task_dir: Path) -> dict[str, str]:
    names = [
        "API_RESPONSE.md",
        "raw_api_response.json",
        "execution_engine_result.json",
        "ACTION_APPLY_RESULT.json",
        "MANUAL_EXECUTION_HANDOFF.md",
    ]
    return {name: str(task_dir / name) for name in names if (task_dir / name).exists()}


def _extract_files_changed(api_response: str, action_apply: dict[str, Any]) -> list[str]:
    files: set[str] = set()

    for key in ["files_changed", "changed_files", "modified_files", "created_files"]:
        value = action_apply.get(key)
        if isinstance(value, list):
            files.update(str(item) for item in value)

    for match in re.finditer(r"(?:file|path)\s*[:=]\s*`?([\w./\\-]+)`?", api_response, flags=re.IGNORECASE):
        files.add(match.group(1))

    return sorted(files)


def _extract_commands(api_response: str) -> list[str]:
    commands: list[str] = []
    for block in re.findall(r"```(?:bash|powershell|shell|cmd)?\s*(.*?)```", api_response, flags=re.DOTALL | re.IGNORECASE):
        for line in block.splitlines():
            stripped = line.strip()
            if stripped and not stripped.startswith("#"):
                commands.append(stripped)
    return commands


def _extract_tests(commands: list[str], api_response: str) -> list[str]:
    tests = [cmd for cmd in commands if any(token in cmd.lower() for token in ["test", "pytest", "unittest", "py_compile"])]
    if "test" in api_response.lower() and not tests:
        tests.append("mentioned_in_api_response")
    return tests


def _declared_completion(api_response: str, engine_result: dict[str, Any]) -> bool:
    status = str(engine_result.get("status", "")).lower()
    if status in {"action_applied", "manual_handoff_ready", "passed", "completed", "success"}:
        return True
    lowered = api_response.lower()
    return any(phrase in lowered for phrase in ["completed", "done", "finished", "all checks passed"])


def collect_result(
    round_id: str,
    task_id: str | None = None,
    execution_root: str | Path = DEFAULT_EXECUTION_ROOT,
    results_root: str | Path = DEFAULT_RESULTS_ROOT,
) -> dict[str, Any]:
    task_id = task_id or round_id
    execution_root = _resolve_path(execution_root)
    results_root = _resolve_path(results_root)

    task_dir = execution_root / task_id
    result_dir = results_root / round_id
    api_response_path = task_dir / "API_RESPONSE.md"
    action_apply_path = task_dir / "ACTION_APPLY_RESULT.json"
    engine_result_path = task_dir / "execution_engine_result.json"

    api_response = _read_text(api_response_path)
    action_apply = _read_json(action_apply_path)
    engine_result = _read_json(engine_result_path)
    source_artifacts = _existing_artifacts(task_dir)

    commands_run = _extract_commands(api_response)
    tests_run = _extract_tests(commands_run, api_response)
    files_changed = _extract_files_changed(api_response, action_apply)
    known_risks: list[str] = []

    if not api_response_path.exists():
        status = "missing_result"
        declared_completion = False
        known_risks.append("API_RESPONSE.md is missing.")
    else:
        status = "collected"
        declared_completion = _declared_completion(api_response, engine_result)

    result = {
        "round_id": round_id,
        "task_id": task_id,
        "status": status,
        "declared_completion": declared_completion,
        "files_changed": files_changed,
        "commands_run": commands_run,
        "tests_run": tests_run,
        "known_risks": known_risks,
        "source_artifacts": source_artifacts,
        "collected_at": now(),
    }

    _write_json(result_dir / "RESULT.json", result)
    _write_text(result_dir / "PATCH_SUMMARY.md", build_patch_summary(result, api_response))
    _write_text(result_dir / "TEST_OUTPUT.md", build_test_output(result))
    _write_text(result_dir / "CONCLUSION.md", build_conclusion(result))
    task_result_path = result_dir / "TASK_RESULTS" / f"{task_id}.md"
    _write_text(task_result_path, build_task_result(result, api_response))
    result["task_result_path"] = str(task_result_path)
    _write_json(result_dir / "RESULT.json", result)

    return result


def build_patch_summary(result: dict[str, Any], api_response: str) -> str:
    files = result.get("files_changed") or []
    files_text = "\n".join(f"- {item}" for item in files) if files else "- No changed files detected by collector."
    return f"""# Patch Summary

Round: `{result.get("round_id")}`

Task: `{result.get("task_id")}`

Status: `{result.get("status")}`

## Files Changed

{files_text}

## Source Preview

```text
{api_response[:2000] if api_response else "No API_RESPONSE.md available."}
```
"""


def build_test_output(result: dict[str, Any]) -> str:
    tests = result.get("tests_run") or []
    tests_text = "\n".join(f"- {item}" for item in tests) if tests else "- No tests detected by collector."
    return f"""# Test Output

Round: `{result.get("round_id")}`

Task: `{result.get("task_id")}`

## Tests Run

{tests_text}
"""


def build_conclusion(result: dict[str, Any]) -> str:
    risks = result.get("known_risks") or []
    risks_text = "\n".join(f"- {item}" for item in risks) if risks else "- No collector risks recorded."
    return f"""# Conclusion

Round: `{result.get("round_id")}`

Task: `{result.get("task_id")}`

Status: `{result.get("status")}`

Declared Completion: `{result.get("declared_completion")}`

## Known Risks

{risks_text}
"""


def build_task_result(result: dict[str, Any], api_response: str) -> str:
    files = result.get("files_changed") or []
    commands = result.get("commands_run") or []
    tests = result.get("tests_run") or []
    risks = result.get("known_risks") or []
    source_artifacts = result.get("source_artifacts") or {}

    files_text = "\n".join(f"- {item}" for item in files) if files else "- No changed files detected by collector."
    commands_text = "\n".join(f"- `{item}`" for item in commands) if commands else "- No commands detected by collector."
    tests_text = "\n".join(f"- `{item}`" for item in tests) if tests else "- No tests detected by collector."
    risks_text = "\n".join(f"- {item}" for item in risks) if risks else "- No collector risks recorded."
    artifacts_text = (
        "\n".join(f"- `{name}`: `{path}`" for name, path in source_artifacts.items())
        if source_artifacts
        else "- No source artifacts recorded."
    )

    return f"""# Task Result

Round: `{result.get("round_id")}`

Task: `{result.get("task_id")}`

Status: `{result.get("status")}`

Declared Completion: `{result.get("declared_completion")}`

Collected At: `{result.get("collected_at")}`

## Files Changed

{files_text}

## Commands Run

{commands_text}

## Tests Run

{tests_text}

## Known Risks

{risks_text}

## Source Artifacts

{artifacts_text}

## Source Preview

```text
{api_response[:2000] if api_response else "No API_RESPONSE.md available."}
```
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Collect execution_engine output into a standard round result package.")
    parser.add_argument("--round-id", required=True)
    parser.add_argument("--task-id")
    parser.add_argument("--execution-root", default=str(DEFAULT_EXECUTION_ROOT))
    parser.add_argument("--results-root", default=str(DEFAULT_RESULTS_ROOT))
    args = parser.parse_args()

    result = collect_result(
        round_id=args.round_id,
        task_id=args.task_id,
        execution_root=args.execution_root,
        results_root=args.results_root,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
