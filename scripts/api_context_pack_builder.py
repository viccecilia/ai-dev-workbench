from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT_DIR = ROOT / "runtime" / "api_context"
DEFAULT_RESULTS_ROOT = ROOT / "runtime" / "results"
DEFAULT_PROJECT_STATE_DIR = ROOT / "runtime" / "project_state"
DEFAULT_VERIFICATION_DIR = ROOT / "runtime" / "verification"
DEFAULT_ITERATION_DIR = ROOT / "runtime" / "iteration_loop"
DEFAULT_QUEUE_PATH = ROOT / "workbench_execution_queue" / "queue.json"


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
    except json.JSONDecodeError as exc:
        return {"_read_error": str(exc)}
    return data if isinstance(data, dict) else {"value": data}


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def display_path(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT)).replace("\\", "/")
    except ValueError:
        return str(path).replace("\\", "/")


def first_nonempty(*values: Any) -> str:
    for value in values:
        if value is None:
            continue
        text = str(value).strip()
        if text:
            return text
    return ""


def infer_round_id(
    round_id: str | None,
    iteration_dir: Path,
    results_root: Path,
    queue_path: Path,
) -> str:
    if round_id:
        return round_id
    current = read_json(iteration_dir / "CURRENT_ROUND.json")
    candidate = first_nonempty(current.get("round_id"), current.get("id"))
    if candidate:
        return candidate
    queue = read_json(queue_path)
    rounds = queue.get("rounds") if isinstance(queue.get("rounds"), list) else []
    for item in reversed(rounds):
        candidate = first_nonempty(item.get("round_id"), item.get("id"))
        if candidate and str(item.get("status", "")).lower() in {"running", "blocked", "failed", "accepted"}:
            return candidate
    result_dirs = [path for path in results_root.iterdir() if path.is_dir()] if results_root.exists() else []
    if result_dirs:
        return max(result_dirs, key=lambda path: path.stat().st_mtime).name
    return ""


def read_task_results(task_results_dir: Path) -> list[dict[str, str]]:
    if not task_results_dir.exists():
        return []
    items: list[dict[str, str]] = []
    for path in sorted(task_results_dir.glob("*.md")):
        items.append(
            {
                "task_id": path.stem,
                "path": display_path(path),
                "content": read_text(path),
            }
        )
    return items


def find_queue_round(queue_path: Path, round_id: str) -> dict[str, Any]:
    queue = read_json(queue_path)
    rounds = queue.get("rounds") if isinstance(queue.get("rounds"), list) else []
    for item in rounds:
        if first_nonempty(item.get("round_id"), item.get("id")) == round_id:
            return item if isinstance(item, dict) else {}
    return {}


def build_markdown(pack: dict[str, Any]) -> str:
    judgment = pack.get("judgment_request", {})
    error = pack.get("error_context", {})
    result = pack.get("result_context", {})
    round_context = pack.get("round_context", {})
    task_context = pack.get("task_context", {})
    blueprint = pack.get("blueprint_context", {})
    roadmap = pack.get("roadmap_context", {})
    task_results = task_context.get("task_results") if isinstance(task_context.get("task_results"), list) else []
    task_lines = "\n".join(f"- `{item.get('task_id')}`: {item.get('path')}" for item in task_results) or "- No task result files found."
    return f"""# API Context Pack

Generated At: `{pack.get("generated_at", "")}`

Round: `{round_context.get("round_id", "")}`

## Judgment Request

- question: {judgment.get("question", "")}
- allowed actions: `{", ".join(judgment.get("requested_action_options", []))}`
- default safe action: `{judgment.get("default_safe_action", "")}`

## Blueprint Context

- project_id: `{blueprint.get("project_id", "")}`
- current_phase: `{blueprint.get("current_phase", "")}`
- current_layer: `{blueprint.get("current_layer", "")}`
- blueprint_status_path: `{blueprint.get("blueprint_status_path", "")}`

## Roadmap Context

- current_strategy: `{roadmap.get("current_strategy", "")}`
- total_rounds: `{roadmap.get("total_rounds", 0)}`
- accepted_rounds: `{roadmap.get("accepted_rounds", 0)}`
- failed_rounds: `{roadmap.get("failed_rounds", 0)}`
- blocked_rounds: `{roadmap.get("blocked_rounds", 0)}`

## Round Context

- round_id: `{round_context.get("round_id", "")}`
- status: `{round_context.get("status", "")}`
- execution_mode: `{round_context.get("execution_mode", "")}`
- package_path: `{round_context.get("round_package_path", "")}`

## Task Context

- task_id: `{task_context.get("task_id", "")}`
- task_status: `{task_context.get("task_status", "")}`

### Task Results

{task_lines}

## Result Context

- result_path: `{result.get("result_path", "")}`
- round_summary_path: `{result.get("round_summary_path", "")}`
- test_output_path: `{result.get("test_output_path", "")}`
- verification_result_path: `{result.get("verification_result_path", "")}`
- gate_decision_path: `{result.get("gate_decision_path", "")}`
- gate_status: `{result.get("gate_status", "")}`
- next_allowed_action: `{result.get("next_allowed_action", "")}`

## Error Context

- has_error: `{error.get("has_error", False)}`
- error_type: `{error.get("error_type", "")}`
- failure_type: `{error.get("failure_type", "")}`
- scope_drift: `{error.get("scope_drift", False)}`
- retry_count: `{error.get("retry_count", 0)}`

## Round Summary

```text
{result.get("round_summary_excerpt", "")}
```

## Test Output

```text
{result.get("test_output_excerpt", "")}
```
"""


def build_api_context_pack(
    round_id: str | None = None,
    output_dir: str | Path = DEFAULT_OUTPUT_DIR,
    results_root: str | Path = DEFAULT_RESULTS_ROOT,
    project_state_dir: str | Path = DEFAULT_PROJECT_STATE_DIR,
    verification_dir: str | Path = DEFAULT_VERIFICATION_DIR,
    iteration_dir: str | Path = DEFAULT_ITERATION_DIR,
    queue_path: str | Path = DEFAULT_QUEUE_PATH,
) -> dict[str, Any]:
    output_dir = resolve_workspace_path(output_dir)
    results_root = resolve_workspace_path(results_root)
    project_state_dir = resolve_workspace_path(project_state_dir)
    verification_dir = resolve_workspace_path(verification_dir)
    iteration_dir = resolve_workspace_path(iteration_dir)
    queue_path = resolve_workspace_path(queue_path)
    round_id = infer_round_id(round_id, iteration_dir=iteration_dir, results_root=results_root, queue_path=queue_path)
    archive_dir = results_root / round_id if round_id else results_root / ""
    queue_round = find_queue_round(queue_path, round_id)

    progress = read_json(project_state_dir / "PROJECT_PROGRESS.json")
    phase = read_json(project_state_dir / "CURRENT_PHASE.json")
    strategy = read_json(project_state_dir / "ROUND_STRATEGY.json")
    gate = read_json(verification_dir / "GATE_DECISION.json")
    verification = read_json(verification_dir / "VERIFICATION_RESULT.json")
    result = read_json(archive_dir / "RESULT.json")
    round_summary = read_text(archive_dir / "ROUND_SUMMARY.md")
    test_output = read_text(archive_dir / "TEST_OUTPUT.md")
    task_results = read_task_results(archive_dir / "TASK_RESULTS")
    gate_matches = str(gate.get("round_id") or "") == round_id
    verification_matches = str(verification.get("round_id") or "") == round_id
    verification_reasons = verification.get("reasons") if isinstance(verification.get("reasons"), list) else []
    gate_reasons = gate.get("reasons") if isinstance(gate.get("reasons"), list) else []
    has_error = bool(gate_reasons or verification_reasons or str(gate.get("gate_status", "")).lower() in {"fail", "needs_human"})
    scope_drift = bool(
        gate.get("next_allowed_action") == "stop_due_to_drift"
        or not (verification.get("checks", {}) if isinstance(verification.get("checks"), dict) else {}).get("scope_clean", True)
    )

    pack = {
        "schema_version": "api_context_pack.v1",
        "generated_at": now(),
        "round_id": round_id,
        "blueprint_context": {
            "project_id": first_nonempty(progress.get("project_id"), "workbench_self"),
            "blueprint_status_path": display_path(project_state_dir / "PROJECT_BLUEPRINT_STATUS.md"),
            "current_phase": first_nonempty(phase.get("phase"), progress.get("current_phase")),
            "current_layer": first_nonempty(progress.get("current_focus")),
            "completed_capabilities": progress.get("completed_capabilities", []),
            "next_recommendation": read_text(project_state_dir / "PROJECT_BLUEPRINT_STATUS.md"),
        },
        "roadmap_context": {
            "roadmap_path": display_path(project_state_dir / "ROUND_STRATEGY.json"),
            "current_strategy": first_nonempty(strategy.get("strategy"), progress.get("current_strategy")),
            "strategy_reason": first_nonempty(strategy.get("reason")),
            "progress_path": display_path(project_state_dir / "PROJECT_PROGRESS.json"),
            "total_rounds": progress.get("total_rounds", 0),
            "accepted_rounds": progress.get("accepted_rounds", 0),
            "failed_rounds": progress.get("failed_rounds", 0),
            "blocked_rounds": progress.get("blocked_rounds", 0),
        },
        "round_context": {
            "round_id": round_id,
            "round_name": first_nonempty(queue_round.get("name"), round_id),
            "round_goal": "",
            "round_package_path": first_nonempty(queue_round.get("path")),
            "execution_mode": first_nonempty(queue_round.get("execution_mode")),
            "status": first_nonempty(queue_round.get("status")),
            "allowed_scope": [],
            "forbidden_scope": [],
            "acceptance_criteria": [],
        },
        "task_context": {
            "task_id": first_nonempty(result.get("task_id"), queue_round.get("task_id"), round_id),
            "task_name": first_nonempty(result.get("task_id"), queue_round.get("task_id")),
            "task_goal": "",
            "task_status": first_nonempty(result.get("status"), queue_round.get("status")),
            "expected_outputs": result.get("files_changed", []) if isinstance(result.get("files_changed"), list) else [],
            "constraints": [],
            "task_results": task_results,
        },
        "result_context": {
            "result_path": display_path(archive_dir / "RESULT.json"),
            "round_summary_path": display_path(archive_dir / "ROUND_SUMMARY.md"),
            "patch_summary_path": display_path(archive_dir / "PATCH_SUMMARY.md"),
            "test_output_path": display_path(archive_dir / "TEST_OUTPUT.md"),
            "conclusion_path": display_path(archive_dir / "CONCLUSION.md"),
            "verification_result_path": display_path(verification_dir / "VERIFICATION_RESULT.json"),
            "gate_decision_path": display_path(verification_dir / "GATE_DECISION.json"),
            "gate_status": first_nonempty(gate.get("gate_status")) if gate_matches else "",
            "next_allowed_action": first_nonempty(gate.get("next_allowed_action")) if gate_matches else "",
            "verification_status": first_nonempty(verification.get("verification_status"), verification.get("status")) if verification_matches else "",
            "round_summary_excerpt": round_summary[:4000],
            "test_output_excerpt": test_output[:4000],
        },
        "error_context": {
            "has_error": has_error,
            "error_type": "gate_or_verification" if has_error else "",
            "error_message": "; ".join(str(item) for item in [*gate_reasons, *verification_reasons]),
            "failure_type": "",
            "verification_reasons": verification_reasons,
            "scope_drift": scope_drift,
            "retry_count": 0,
            "last_failed_round_id": round_id if has_error else "",
        },
        "judgment_request": {
            "question": "Decide whether Workbench should continue, retry, supplement the task, supplement the round, or stop.",
            "requested_action_options": ["continue", "retry", "supplement_task", "supplement_round", "stop"],
            "decision_required": True,
            "default_safe_action": "stop" if has_error else "continue",
            "human_required_if_uncertain": True,
        },
        "source_paths": {
            "project_blueprint_status": display_path(project_state_dir / "PROJECT_BLUEPRINT_STATUS.md"),
            "project_progress": display_path(project_state_dir / "PROJECT_PROGRESS.json"),
            "round_summary": display_path(archive_dir / "ROUND_SUMMARY.md"),
            "verification_result": display_path(verification_dir / "VERIFICATION_RESULT.json"),
            "gate_decision": display_path(verification_dir / "GATE_DECISION.json"),
            "test_output": display_path(archive_dir / "TEST_OUTPUT.md"),
        },
        "missing_sources": [
            display_path(path)
            for path in [
                project_state_dir / "PROJECT_BLUEPRINT_STATUS.md",
                project_state_dir / "PROJECT_PROGRESS.json",
                archive_dir / "ROUND_SUMMARY.md",
                verification_dir / "VERIFICATION_RESULT.json",
                verification_dir / "GATE_DECISION.json",
                archive_dir / "TEST_OUTPUT.md",
            ]
            if not path.exists()
        ],
    }

    write_json(output_dir / "API_CONTEXT_PACK.json", pack)
    write_text(output_dir / "API_CONTEXT_PACK.md", build_markdown(pack))
    return pack


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a standard API context pack for ChatGPT / DeepSeek judgment.")
    parser.add_argument("--round-id")
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR))
    parser.add_argument("--results-root", default=str(DEFAULT_RESULTS_ROOT))
    parser.add_argument("--project-state-dir", default=str(DEFAULT_PROJECT_STATE_DIR))
    parser.add_argument("--verification-dir", default=str(DEFAULT_VERIFICATION_DIR))
    parser.add_argument("--iteration-dir", default=str(DEFAULT_ITERATION_DIR))
    parser.add_argument("--queue-path", default=str(DEFAULT_QUEUE_PATH))
    args = parser.parse_args()

    pack = build_api_context_pack(
        round_id=args.round_id,
        output_dir=args.output_dir,
        results_root=args.results_root,
        project_state_dir=args.project_state_dir,
        verification_dir=args.verification_dir,
        iteration_dir=args.iteration_dir,
        queue_path=args.queue_path,
    )
    print(json.dumps({"status": "context_pack_generated", "round_id": pack.get("round_id")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
