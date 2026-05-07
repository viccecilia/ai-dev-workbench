from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

DEFAULT_RESULTS_ROOT = ROOT / "runtime" / "results"
DEFAULT_VERIFICATION_DIR = ROOT / "runtime" / "verification"


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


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


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def bullet(items: list[Any], empty: str) -> str:
    values = [str(item) for item in items if str(item).strip()]
    return "\n".join(f"- {item}" for item in values) if values else f"- {empty}"


def display_path(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def load_matching_json(path: Path, round_id: str) -> dict[str, Any]:
    data = read_json(path)
    if not data:
        return {}
    if str(data.get("round_id") or "") == round_id:
        return data
    return {}


def summarize_task_results(task_results_dir: Path) -> tuple[str, list[Path]]:
    task_files = sorted(task_results_dir.glob("*.md")) if task_results_dir.exists() else []
    if not task_files:
        return "- No task result files found.", []

    lines = []
    for task_file in task_files:
        content = read_text(task_file)
        status_line = next((line for line in content.splitlines() if line.startswith("Status:")), "Status: `unknown`")
        lines.append(f"- `{task_file.stem}`: {status_line.replace('Status: ', '')} ({display_path(task_file)})")
    return "\n".join(lines), task_files


def build_round_summary(
    round_id: str,
    result: dict[str, Any],
    verification: dict[str, Any],
    gate: dict[str, Any],
    task_results_text: str,
    test_output: str,
    archive_dir: Path,
) -> str:
    files_changed = result.get("files_changed") if isinstance(result.get("files_changed"), list) else []
    known_risks = result.get("known_risks") if isinstance(result.get("known_risks"), list) else []
    verification_checks = verification.get("checks") if isinstance(verification.get("checks"), dict) else {}
    gate_checks = gate.get("checks") if isinstance(gate.get("checks"), dict) else {}
    gate_reasons = gate.get("reasons") if isinstance(gate.get("reasons"), list) else []

    verification_lines = [
        f"status: `{verification.get('status', 'unknown')}`",
        f"passed: `{verification.get('passed', 'unknown')}`",
    ]
    verification_lines.extend(f"{key}: `{value}`" for key, value in verification_checks.items())

    gate_lines = [
        f"gate_status: `{gate.get('gate_status', 'unknown')}`",
        f"next_allowed_action: `{gate.get('next_allowed_action', 'unknown')}`",
    ]
    gate_lines.extend(f"{key}: `{value}`" for key, value in gate_checks.items())

    acceptance_lines = []
    if gate.get("gate_status") == "pass":
        acceptance_lines.append("Workbench Gate passed this round.")
    elif gate:
        acceptance_lines.append("Workbench Gate did not pass this round.")
    else:
        acceptance_lines.append("No matching gate decision was found for this round.")
    if gate_reasons:
        acceptance_lines.extend(f"Gate reason: {item}" for item in gate_reasons)

    next_suggestion = "Continue with the next ready round." if gate.get("next_allowed_action") == "start_next_ready_round" else "Stop and inspect the gate decision before continuing."

    return f"""# Round Summary

Round: `{round_id}`

Generated At: `{now()}`

Archive: `{display_path(archive_dir)}`

## What Changed

{bullet(files_changed, "No changed files recorded in RESULT.json.")}

## Task Status

{task_results_text}

## Verification Result

{bullet(verification_lines, "No matching verification result found.")}

## Test Output

```text
{test_output[:2000] if test_output else "No TEST_OUTPUT.md found in this round archive."}
```

## Collaboration Acceptance

{bullet(acceptance_lines, "No collaboration acceptance result recorded.")}

## Incomplete Or Risks

{bullet(known_risks, "No known risks recorded.")}

## Next Recommendation

- {next_suggestion}

## Gate Evidence

{bullet(gate_lines, "No matching gate decision found.")}
"""


def generate_round_summary(
    round_id: str,
    results_root: str | Path = DEFAULT_RESULTS_ROOT,
    verification_dir: str | Path = DEFAULT_VERIFICATION_DIR,
) -> dict[str, Any]:
    results_root = resolve_workspace_path(results_root)
    verification_dir = resolve_workspace_path(verification_dir)
    archive_dir = results_root / round_id
    result_path = archive_dir / "RESULT.json"
    summary_path = archive_dir / "ROUND_SUMMARY.md"

    result = read_json(result_path)
    test_output = read_text(archive_dir / "TEST_OUTPUT.md")
    verification = load_matching_json(verification_dir / "VERIFICATION_RESULT.json", round_id)
    gate = load_matching_json(verification_dir / "GATE_DECISION.json", round_id)
    task_results_text, task_files = summarize_task_results(archive_dir / "TASK_RESULTS")

    summary = build_round_summary(
        round_id=round_id,
        result=result,
        verification=verification,
        gate=gate,
        task_results_text=task_results_text,
        test_output=test_output,
        archive_dir=archive_dir,
    )
    write_text(summary_path, summary)
    return {
        "round_id": round_id,
        "summary_path": str(summary_path),
        "result_exists": result_path.exists(),
        "task_results_count": len(task_files),
        "verification_found": bool(verification),
        "gate_found": bool(gate),
        "status": "summary_generated",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate ROUND_SUMMARY.md for a round result archive.")
    parser.add_argument("--round-id", required=True)
    parser.add_argument("--results-root", default=str(DEFAULT_RESULTS_ROOT))
    parser.add_argument("--verification-dir", default=str(DEFAULT_VERIFICATION_DIR))
    args = parser.parse_args()

    result = generate_round_summary(
        round_id=args.round_id,
        results_root=args.results_root,
        verification_dir=args.verification_dir,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
