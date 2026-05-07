from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

try:
    from scripts.project_context import get_project_context
except ModuleNotFoundError:
    sys.path.append(str(Path(__file__).resolve().parent))
    from project_context import get_project_context


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_QUEUE_PATH = ROOT / "workbench_execution_queue" / "queue.json"
DEFAULT_RESULTS_ROOT = ROOT / "runtime" / "results"
DEFAULT_PHASE_PATH = ROOT / "runtime" / "project_state" / "CURRENT_PHASE.json"
DEFAULT_STRATEGY_PATH = ROOT / "runtime" / "project_state" / "ROUND_STRATEGY.json"
DEFAULT_OUTPUT_PATH = ROOT / "runtime" / "project_state" / "PROJECT_PROGRESS.json"


CAPABILITY_KEYWORDS = {
    "ui_control_room": ["ROUND-UI", "CONTROL_ROOM", "CONTROL ROOM"],
    "queue_runner": ["ROUND-SYS-002", "ROUND_QUEUE_RUNNER", "AUTO-ADVANCE"],
    "execution_bridge": ["ROUND-SYS-003", "EXECUTION_INTEGRATION", "EXECUTION BRIDGE"],
    "real_round_validation": ["ROUND-SYS-004", "REAL_ROUND"],
    "local_safe_executor": ["ROUND-SYS-005", "LOCAL_SAFE"],
    "local_action_registry": ["ROUND-SYS-006", "LOCAL_ACTION", "ACTION_REGISTRY"],
    "goal_to_round_generator": ["ROUND-SYS-007", "GOAL", "ROUND_AUTO"],
    "general_verification": ["ROUND-SYS-008", "VERIFICATION"],
    "self_iteration": ["ROUND-SYS-009", "AUTO_LOOP", "SELF_ITERATION"],
    "result_archive": ["ROUND-SYS-010", "ROUND_SUMMARY", "TASK_RESULTS"],
    "project_control": ["ROUND-SYS-012", "PROJECT_PHASE", "ROUND_STRATEGY"],
    "strategy_action_generator": ["ROUND-SYS-013", "STRATEGY_ACTION"],
    "self_healing": ["ROUND-SYS-014", "FAILURE", "RECOVERY", "DECISION"],
}


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def resolve_workspace_path(path: str | Path) -> Path:
    value = Path(path)
    return value if value.is_absolute() else ROOT / value


def load_project_context() -> dict[str, str]:
    try:
        return get_project_context(prefer_legacy_self=False)
    except Exception:
        return {}


def context_path(context: dict[str, str], key: str, filename: str | None = None) -> Path | None:
    value = context.get(key)
    if not value:
        return None
    base = Path(value)
    return base / filename if filename else base


def select_project_input_path(
    path: str | Path,
    legacy_default: Path,
    context: dict[str, str],
    key: str,
    filename: str | None = None,
    force: bool = False,
) -> Path:
    current = resolve_workspace_path(path)
    if not context or (not force and current != legacy_default):
        return current
    candidate = context_path(context, key, filename)
    if candidate and candidate.exists():
        return candidate
    return current


def select_project_output_path(
    path: str | Path,
    legacy_default: Path,
    context: dict[str, str],
    key: str,
    filename: str,
    force: bool = False,
) -> Path:
    current = resolve_workspace_path(path)
    if not context or (not force and current != legacy_default):
        return current
    project_root = context.get("project_root")
    candidate = context_path(context, key, filename)
    if candidate and project_root and Path(project_root).exists():
        return candidate
    return current


def read_json(path: str | Path, default: Any | None = None) -> Any:
    target = resolve_workspace_path(path)
    if not target.exists():
        return {} if default is None else default
    try:
        return json.loads(target.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError:
        return {} if default is None else default


def write_json(path: str | Path, data: dict[str, Any]) -> None:
    target = resolve_workspace_path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def round_id_of(round_item: dict[str, Any]) -> str:
    return str(round_item.get("round_id") or round_item.get("id") or "")


def status_of(round_item: dict[str, Any]) -> str:
    return str(round_item.get("status") or "").lower()


def load_rounds(queue_path: str | Path) -> list[dict[str, Any]]:
    queue = read_json(queue_path, default={"rounds": []})
    rounds = queue.get("rounds") if isinstance(queue, dict) else []
    return [item for item in rounds if isinstance(item, dict)] if isinstance(rounds, list) else []


def count_rounds_by_status(rounds: list[dict[str, Any]]) -> dict[str, int]:
    return {
        "accepted": sum(1 for item in rounds if status_of(item) in {"accepted", "completed"}),
        "failed": sum(1 for item in rounds if status_of(item) == "failed"),
        "blocked": sum(1 for item in rounds if status_of(item) == "blocked"),
        "ready": sum(1 for item in rounds if status_of(item) == "ready"),
        "running": sum(1 for item in rounds if status_of(item) == "running"),
    }


def latest_round(rounds: list[dict[str, Any]]) -> dict[str, Any]:
    if not rounds:
        return {}
    return rounds[-1]


def load_round_summaries(results_root: str | Path) -> dict[str, str]:
    root = resolve_workspace_path(results_root)
    if not root.exists():
        return {}
    summaries: dict[str, str] = {}
    for path in sorted(root.glob("ROUND-*/ROUND_SUMMARY.md")):
        summaries[path.parent.name] = path.read_text(encoding="utf-8", errors="replace")
    return summaries


def detect_completed_capabilities(rounds: list[dict[str, Any]], summaries: dict[str, str]) -> list[str]:
    accepted_round_ids = {
        round_id_of(item).upper()
        for item in rounds
        if status_of(item) in {"accepted", "completed"}
    }
    accepted_text = "\n".join(sorted(accepted_round_ids))
    summary_text = "\n".join(summaries.values()).upper()
    detected: list[str] = []
    for capability, keywords in CAPABILITY_KEYWORDS.items():
        if any(keyword.upper() in accepted_text or keyword.upper() in summary_text for keyword in keywords):
            detected.append(capability)
    return detected


def current_focus_from_state(phase: str, strategy: str, counts: dict[str, int]) -> str:
    if counts["failed"] > 0:
        return "repair failed rounds before expanding"
    if counts["blocked"] > 0 and counts["ready"] == 0:
        return "resolve blocked rounds or generate the next safe ready round"
    if phase == "blueprint":
        return "define project contracts and initial round packages"
    if phase == "structure":
        return "stabilize queue structure and execution contracts"
    if phase == "execution":
        return "continue bounded execution with gate verification"
    if phase == "refinement" or strategy == "refinement":
        return "fix or refine existing execution behavior"
    if phase == "stabilization" or strategy == "polish":
        return "polish stable behavior and reduce residual risk"
    if phase == "product":
        return "prepare operator-facing product workflow"
    return "continue with conservative verified progress"


def track_project_progress(
    results_root: str | Path = DEFAULT_RESULTS_ROOT,
    phase_path: str | Path = DEFAULT_PHASE_PATH,
    strategy_path: str | Path = DEFAULT_STRATEGY_PATH,
    queue_path: str | Path = DEFAULT_QUEUE_PATH,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
    project_context: dict[str, str] | None = None,
    use_project_context: bool = True,
) -> dict[str, Any]:
    context = project_context if project_context is not None else (load_project_context() if use_project_context else {})
    force_context = project_context is not None
    results_root = select_project_input_path(results_root, DEFAULT_RESULTS_ROOT, context, "project_results", force=force_context)
    phase_path = select_project_input_path(phase_path, DEFAULT_PHASE_PATH, context, "project_state", "CURRENT_PHASE.json", force=force_context)
    strategy_path = select_project_input_path(strategy_path, DEFAULT_STRATEGY_PATH, context, "project_state", "ROUND_STRATEGY.json", force=force_context)
    queue_path = select_project_input_path(queue_path, DEFAULT_QUEUE_PATH, context, "project_queue", force=force_context)
    output_path = select_project_output_path(output_path, DEFAULT_OUTPUT_PATH, context, "project_state", "PROJECT_PROGRESS.json", force=force_context)

    rounds = load_rounds(queue_path)
    counts = count_rounds_by_status(rounds)
    phase_state = read_json(phase_path, default={})
    strategy_state = read_json(strategy_path, default={})
    summaries = load_round_summaries(results_root)
    latest = latest_round(rounds)
    phase = str(phase_state.get("phase") or "unknown") if isinstance(phase_state, dict) else "unknown"
    strategy = str(strategy_state.get("strategy") or "unknown") if isinstance(strategy_state, dict) else "unknown"
    latest_round_id = round_id_of(latest)

    progress = {
        "total_rounds": len(rounds),
        "accepted_rounds": counts["accepted"],
        "failed_rounds": counts["failed"],
        "blocked_rounds": counts["blocked"],
        "ready_rounds": counts["ready"],
        "running_rounds": counts["running"],
        "current_phase": phase,
        "current_phase_confidence": phase_state.get("confidence", "unknown") if isinstance(phase_state, dict) else "unknown",
        "current_strategy": strategy,
        "current_strategy_round_type": strategy_state.get("next_round_type", "") if isinstance(strategy_state, dict) else "",
        "latest_round": {
            "round_id": latest_round_id,
            "status": status_of(latest),
            "path": latest.get("path", ""),
            "task_id": latest.get("task_id", ""),
            "execution_mode": latest.get("execution_mode", ""),
        },
        "completed_capabilities": detect_completed_capabilities(rounds, summaries),
        "current_focus": current_focus_from_state(phase, strategy, counts),
        "round_summaries_count": len(summaries),
        "generated_at": now(),
        "source_paths": {
            "queue": str(resolve_workspace_path(queue_path)),
            "results": str(resolve_workspace_path(results_root)),
            "phase": str(resolve_workspace_path(phase_path)),
            "strategy": str(resolve_workspace_path(strategy_path)),
        },
    }
    write_json(output_path, progress)
    return progress


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate PROJECT_PROGRESS.json from queue, phase, strategy, and results.")
    parser.add_argument("--results-root", default=str(DEFAULT_RESULTS_ROOT))
    parser.add_argument("--phase-path", default=str(DEFAULT_PHASE_PATH))
    parser.add_argument("--strategy-path", default=str(DEFAULT_STRATEGY_PATH))
    parser.add_argument("--queue-path", default=str(DEFAULT_QUEUE_PATH))
    parser.add_argument("--output-path", default=str(DEFAULT_OUTPUT_PATH))
    args = parser.parse_args()

    result = track_project_progress(
        results_root=args.results_root,
        phase_path=args.phase_path,
        strategy_path=args.strategy_path,
        queue_path=args.queue_path,
        output_path=args.output_path,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
