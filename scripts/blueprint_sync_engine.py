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
DEFAULT_PROGRESS_PATH = ROOT / "runtime" / "project_state" / "PROJECT_PROGRESS.json"
DEFAULT_RESULTS_ROOT = ROOT / "runtime" / "results"
DEFAULT_OUTPUT_PATH = ROOT / "runtime" / "project_state" / "PROJECT_BLUEPRINT_STATUS.md"


CAPABILITY_LABELS = {
    "ui_control_room": "Execution Control Room UI",
    "queue_runner": "Round queue runner",
    "execution_bridge": "Codex execution bridge",
    "real_round_validation": "Real round package validation",
    "local_safe_executor": "Local safe executor",
    "local_action_registry": "Local action registry and executor",
    "goal_to_round_generator": "Goal to round generator",
    "general_verification": "General local action verification",
    "self_iteration": "Self-iteration loop",
    "result_archive": "Round result archive",
    "project_control": "Project phase and strategy control",
    "strategy_action_generator": "Strategy-aware action generation",
    "self_healing": "Failure injection and recovery loop",
}

SUMMARY_KEYWORDS = {
    "Execution Control Room UI": ["CONTROL ROOM", "ROUND-UI"],
    "Round queue runner": ["ROUND_QUEUE_RUNNER", "AUTO ADVANCE", "QUEUE"],
    "Codex execution bridge": ["EXECUTION BRIDGE", "EXECUTION_ENGINE"],
    "Local action registry and executor": ["LOCAL_ACTION", "ACTION_PACKAGE", "REGISTRY"],
    "Goal to round generator": ["GOAL", "ROUND_AUTO", "AUTO ROUND"],
    "General local action verification": ["VERIFICATION", "VERIFICATION_RESULT"],
    "Round result archive": ["ROUND_SUMMARY", "TASK_RESULTS", "ARCHIVE"],
    "Project phase and strategy control": ["CURRENT_PHASE", "ROUND_STRATEGY", "STABILIZATION"],
    "Failure injection and recovery loop": ["FAILURE", "RECOVERY", "RETRY_WITH_FIX", "SELF-HEAL"],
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


def write_text(path: str | Path, text: str) -> None:
    target = resolve_workspace_path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


def load_round_summaries(results_root: str | Path = DEFAULT_RESULTS_ROOT) -> dict[str, str]:
    root = resolve_workspace_path(results_root)
    if not root.exists():
        return {}
    summaries: dict[str, str] = {}
    for path in sorted(root.glob("ROUND-*/ROUND_SUMMARY.md")):
        summaries[path.parent.name] = path.read_text(encoding="utf-8", errors="replace")
    return summaries


def summarize_capabilities(progress: dict[str, Any], summaries: dict[str, str]) -> list[str]:
    labels = [
        CAPABILITY_LABELS.get(str(item), str(item))
        for item in progress.get("completed_capabilities", [])
    ]
    summary_text = "\n".join(summaries.values()).upper()
    for label, keywords in SUMMARY_KEYWORDS.items():
        if label not in labels and any(keyword.upper() in summary_text for keyword in keywords):
            labels.append(label)
    return labels


def current_layer(progress: dict[str, Any]) -> str:
    phase = str(progress.get("current_phase") or "unknown")
    strategy = str(progress.get("current_strategy") or "unknown")
    if progress.get("failed_rounds", 0) > 0:
        return "Recovery and refinement layer"
    if phase == "stabilization" or strategy == "polish":
        return "Stabilization and polish layer"
    if phase == "execution":
        return "Execution automation layer"
    if phase == "structure":
        return "Queue and contract structure layer"
    if phase == "blueprint":
        return "Blueprint and planning layer"
    if phase == "product":
        return "Productization layer"
    return "Project control layer"


def next_recommendation(progress: dict[str, Any]) -> tuple[str, str]:
    failed = int(progress.get("failed_rounds") or 0)
    blocked = int(progress.get("blocked_rounds") or 0)
    ready = int(progress.get("ready_rounds") or 0)
    strategy = str(progress.get("current_strategy") or "")
    phase = str(progress.get("current_phase") or "")

    if failed > 0:
        return "fix", "Failed rounds exist; generate or execute a repair round before expansion."
    if blocked > 0 and ready == 0:
        return "repair", "Blocked rounds exist and no ready round is available; resolve queue blockers first."
    if strategy == "polish" or phase == "stabilization":
        return "polish", "Project is stable; continue bounded polish rounds and avoid broad expansion."
    if strategy == "expansion" or phase == "execution":
        return "expand", "Execution phase is active; a bounded expansion round is appropriate."
    return "pause", "Insufficient project signal; pause for blueprint or operator review."


def build_blueprint_markdown(progress: dict[str, Any], summaries: dict[str, str]) -> str:
    capabilities = summarize_capabilities(progress, summaries)
    recommendation_type, recommendation = next_recommendation(progress)
    latest = progress.get("latest_round") if isinstance(progress.get("latest_round"), dict) else {}
    completed_text = "\n".join(f"- {item}" for item in capabilities) if capabilities else "- No completed modules detected yet."
    summary_rounds = ", ".join(sorted(summaries.keys())[-8:]) if summaries else "none"

    return f"""# Project Blueprint Status

Generated At: `{now()}`

## Current Blueprint Phase

- phase: `{progress.get("current_phase", "unknown")}`
- confidence: `{progress.get("current_phase_confidence", "unknown")}`
- strategy: `{progress.get("current_strategy", "unknown")}`
- strategy_round_type: `{progress.get("current_strategy_round_type", "")}`

## Progress Counters

- total_rounds: `{progress.get("total_rounds", 0)}`
- accepted_rounds: `{progress.get("accepted_rounds", 0)}`
- failed_rounds: `{progress.get("failed_rounds", 0)}`
- blocked_rounds: `{progress.get("blocked_rounds", 0)}`
- ready_rounds: `{progress.get("ready_rounds", 0)}`
- running_rounds: `{progress.get("running_rounds", 0)}`

## Completed Modules

{completed_text}

## Current Layer

{current_layer(progress)}

## Latest Round

- round_id: `{latest.get("round_id", "")}`
- status: `{latest.get("status", "")}`
- task_id: `{latest.get("task_id", "")}`
- execution_mode: `{latest.get("execution_mode", "")}`

## Round Summary Evidence

- summaries_count: `{len(summaries)}`
- recent_summaries: `{summary_rounds}`

## Next Recommendation

- decision: `{recommendation_type}`
- reason: {recommendation}

## Sync Sources

- PROJECT_PROGRESS.json
- runtime/results/*/ROUND_SUMMARY.md
"""


def sync_blueprint_status(
    progress_path: str | Path = DEFAULT_PROGRESS_PATH,
    results_root: str | Path = DEFAULT_RESULTS_ROOT,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
    project_context: dict[str, str] | None = None,
    use_project_context: bool = True,
) -> dict[str, Any]:
    context = project_context if project_context is not None else (load_project_context() if use_project_context else {})
    force_context = project_context is not None
    progress_path = select_project_input_path(progress_path, DEFAULT_PROGRESS_PATH, context, "project_state", "PROJECT_PROGRESS.json", force=force_context)
    results_root = select_project_input_path(results_root, DEFAULT_RESULTS_ROOT, context, "project_results", force=force_context)
    output_path = select_project_output_path(output_path, DEFAULT_OUTPUT_PATH, context, "project_state", "PROJECT_BLUEPRINT_STATUS.md", force=force_context)

    progress = read_json(progress_path, default={})
    if not isinstance(progress, dict):
        progress = {}
    summaries = load_round_summaries(results_root)
    markdown = build_blueprint_markdown(progress, summaries)
    write_text(output_path, markdown)
    recommendation_type, recommendation = next_recommendation(progress)
    return {
        "status": "blueprint_status_generated",
        "output_path": str(resolve_workspace_path(output_path)),
        "current_phase": progress.get("current_phase", "unknown"),
        "current_layer": current_layer(progress),
        "completed_modules_count": len(summarize_capabilities(progress, summaries)),
        "round_summaries_count": len(summaries),
        "next_recommendation": {
            "decision": recommendation_type,
            "reason": recommendation,
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Sync project progress into PROJECT_BLUEPRINT_STATUS.md.")
    parser.add_argument("--progress-path", default=str(DEFAULT_PROGRESS_PATH))
    parser.add_argument("--results-root", default=str(DEFAULT_RESULTS_ROOT))
    parser.add_argument("--output-path", default=str(DEFAULT_OUTPUT_PATH))
    args = parser.parse_args()

    result = sync_blueprint_status(
        progress_path=args.progress_path,
        results_root=args.results_root,
        output_path=args.output_path,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
