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
DEFAULT_PHASE_PATH = ROOT / "runtime" / "project_state" / "CURRENT_PHASE.json"
DEFAULT_DECISION_PATH = ROOT / "runtime" / "project_state" / "DECISION_RESULT.json"
DEFAULT_RESULTS_ROOT = ROOT / "runtime" / "results"
DEFAULT_OUTPUT_PATH = ROOT / "runtime" / "project_state" / "ROUND_STRATEGY.json"
DEFAULT_PROGRESS_PATH = ROOT / "runtime" / "project_state" / "PROJECT_PROGRESS.json"
DEFAULT_BLUEPRINT_STATUS_PATH = ROOT / "runtime" / "project_state" / "PROJECT_BLUEPRINT_STATUS.md"
DEFAULT_STRATEGY_OPTIMIZATION_PATH = ROOT / "runtime" / "project_state" / "STRATEGY_OPTIMIZATION.json"

CORE_CAPABILITIES = {
    "goal_to_round_generator",
    "general_verification",
    "result_archive",
    "local_action_registry",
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
        return json.loads(target.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {} if default is None else default


def write_json(path: str | Path, data: dict[str, Any]) -> None:
    target = resolve_workspace_path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def latest_round_summary(results_root: str | Path) -> tuple[str, str]:
    root = resolve_workspace_path(results_root)
    if not root.exists():
        return "", ""
    summaries = sorted(root.glob("ROUND-*/ROUND_SUMMARY.md"), key=lambda path: path.stat().st_mtime, reverse=True)
    if not summaries:
        return "", ""
    path = summaries[0]
    return path.parent.name, path.read_text(encoding="utf-8", errors="replace")


def read_text(path: str | Path) -> str:
    target = resolve_workspace_path(path)
    if not target.exists():
        return ""
    return target.read_text(encoding="utf-8", errors="replace")


def decision_indicates_failure(decision: dict[str, Any], summary_text: str) -> bool:
    status_values = [
        str(decision.get("decision") or ""),
        str(decision.get("status") or ""),
        str(decision.get("gate_status") or ""),
        str(decision.get("result") or ""),
        str(decision.get("next_allowed_action") or ""),
    ]
    joined = " ".join(status_values).lower()
    if any(token in joined for token in ["failed", "failure", "stop_due_to_failure", "fix"]):
        return True
    return any(token in summary_text.lower() for token in ["verification failures detected", "gate_status: `failed`", "stop_due_to_failure"])


def progress_indicates_failure(progress: dict[str, Any], blueprint_text: str) -> bool:
    failed_rounds = int(progress.get("failed_rounds") or 0)
    current_focus = str(progress.get("current_focus") or "").lower()
    blueprint = blueprint_text.lower()
    return (
        failed_rounds > 0
        or "unresolved risk" in blueprint
        or "failed rounds exist" in blueprint
        or "repair failed" in current_focus
    )


def completed_capabilities(progress: dict[str, Any]) -> set[str]:
    return {str(item) for item in progress.get("completed_capabilities") or []}


def progress_missing_core_modules(progress: dict[str, Any], blueprint_text: str = "") -> bool:
    if not progress:
        return False
    capabilities = completed_capabilities(progress)
    blueprint = blueprint_text.lower()
    if "local action registry" in blueprint:
        capabilities.add("local_action_registry")
    if "goal to round generator" in blueprint:
        capabilities.add("goal_to_round_generator")
    if "general local action verification" in blueprint:
        capabilities.add("general_verification")
    if "round result archive" in blueprint:
        capabilities.add("result_archive")
    if not capabilities:
        return True
    return bool(CORE_CAPABILITIES - capabilities)


def progress_indicates_stability(progress: dict[str, Any], blueprint_text: str) -> bool:
    accepted = int(progress.get("accepted_rounds") or 0)
    failed = int(progress.get("failed_rounds") or 0)
    summaries = int(progress.get("round_summaries_count") or 0)
    phase = str(progress.get("current_phase") or "").lower()
    strategy = str(progress.get("current_strategy") or "").lower()
    blueprint = blueprint_text.lower()
    return (
        failed == 0
        and (
            phase == "stabilization"
            or strategy == "polish"
            or "stabilization and polish layer" in blueprint
            or (accepted >= 5 and summaries >= 3)
        )
    )


def strategy_for_project_progress(progress: dict[str, Any], blueprint_text: str) -> dict[str, str] | None:
    if not progress:
        return None
    if progress_indicates_failure(progress, blueprint_text):
        return {
            "strategy": "refinement",
            "next_round_type": "FIX_ROUND",
            "reason": "project progress shows failed rounds or unresolved risk",
        }
    if progress_indicates_stability(progress, blueprint_text):
        return {
            "strategy": "polish",
            "next_round_type": "POLISH_ROUND",
            "reason": "project progress shows continuous success and stabilization",
        }
    if progress_missing_core_modules(progress, blueprint_text=blueprint_text):
        return {
            "strategy": "expansion",
            "next_round_type": "EXPANSION_ROUND",
            "reason": "project progress shows missing core modules",
        }
    return None


def strategy_for_phase(phase: str, decision: dict[str, Any], summary_text: str) -> dict[str, str]:
    if decision_indicates_failure(decision, summary_text):
        return {
            "strategy": "refinement",
            "next_round_type": "FIX_ROUND",
            "reason": "verification failures detected",
        }

    if phase == "execution":
        return {
            "strategy": "expansion",
            "next_round_type": "EXPANSION_ROUND",
            "reason": "execution phase supports bounded expansion after successful rounds",
        }
    if phase == "refinement":
        return {
            "strategy": "refinement",
            "next_round_type": "FIX_ROUND",
            "reason": "refinement phase should focus on fixing or improving existing behavior",
        }
    if phase == "stabilization":
        return {
            "strategy": "polish",
            "next_round_type": "POLISH_ROUND",
            "reason": "stabilization phase should harden, polish, and reduce residual risk",
        }
    if phase == "structure":
        return {
            "strategy": "structure",
            "next_round_type": "STRUCTURE_ROUND",
            "reason": "structure phase should define contracts and avoid complex multi-action execution",
        }
    if phase == "blueprint":
        return {
            "strategy": "planning",
            "next_round_type": "BLUEPRINT_ROUND",
            "reason": "blueprint phase should define goals and constraints before execution",
        }
    if phase == "product":
        return {
            "strategy": "productization",
            "next_round_type": "PRODUCT_ROUND",
            "reason": "product phase should focus on operator workflow and release readiness",
        }
    return {
        "strategy": "planning",
        "next_round_type": "BLUEPRINT_ROUND",
        "reason": f"unknown phase {phase}; fall back to planning",
    }


def build_forbidden_strategy_notes(phase: str) -> list[str]:
    notes = []
    if phase == "structure":
        notes.append("Do not generate complex multi-action rounds in structure phase.")
    notes.extend(
        [
            "Do not generate shell_command actions.",
            "Do not generate arbitrary_python actions.",
            "Do not generate delete_file actions.",
            "Do not write databases or use network requests.",
        ]
    )
    return notes


def apply_strategy_optimization(base: dict[str, str], optimization: dict[str, Any]) -> dict[str, str]:
    if not optimization:
        return base
    action = str(optimization.get("action") or "")
    policy = optimization.get("policy_adjustments") if isinstance(optimization.get("policy_adjustments"), dict) else {}
    new_strategy = str(optimization.get("new_strategy") or policy.get("new_strategy") or policy.get("prefer_next_strategy") or "")

    if action == "redirect_execution" and new_strategy in {"expansion_safe", "safe_expansion"}:
        return {
            "strategy": "expansion_safe",
            "next_round_type": "EXPANSION_SAFE_ROUND",
            "reason": f"strategy optimization redirects execution: {optimization.get('reason', 'new safe target required')}",
        }
    if action == "redirect_execution" and new_strategy in {"consolidation_new_target", "new_target"}:
        return {
            "strategy": "consolidation_new_target",
            "next_round_type": "CONSOLIDATION_NEW_TARGET_ROUND",
            "reason": f"strategy optimization redirects to a new consolidation target: {optimization.get('reason', 'new target required')}",
        }
    if action in {"pause", "stop_auto_generation"} or policy.get("stop_auto_generation"):
        return {
            "strategy": "expansion_safe",
            "next_round_type": "EXPANSION_SAFE_ROUND",
            "reason": f"strategy optimization converts pause/stop into safe expansion: {optimization.get('reason', 'avoid dead stop')}",
        }
    if action == "reduce_polish_rounds" and base.get("strategy") == "polish":
        preferred = str(policy.get("prefer_next_strategy") or "consolidation")
        if preferred in {"pause", "stop"}:
            return {
                "strategy": "expansion_safe",
                "next_round_type": "EXPANSION_SAFE_ROUND",
                "reason": f"strategy optimization converts repeated polish into safe expansion: {optimization.get('reason', 'repeated polish detected')}",
            }
        return {
            "strategy": preferred,
            "next_round_type": "CONSOLIDATION_ROUND" if preferred == "consolidation" else "STOP_ROUND",
            "reason": f"strategy optimization overrides polish: {optimization.get('reason', 'repeated polish detected')}",
        }
    if action in {"require_distinct_value", "review_low_value_rounds"}:
        return {
            "strategy": "refinement",
            "next_round_type": "REFINEMENT_ROUND",
            "reason": f"strategy optimization requires distinct value: {optimization.get('reason', 'low-value execution detected')}",
        }
    if action == "avoid_repeated_action_signature" and base.get("strategy") == "polish":
        return {
            "strategy": "polish",
            "next_round_type": "POLISH_ROUND",
            "reason": f"strategy optimization limits repeated action signatures: {optimization.get('reason', 'repetition detected')}",
        }
    if action == "consolidation":
        return {
            "strategy": "consolidation_new_target",
            "next_round_type": "CONSOLIDATION_NEW_TARGET_ROUND",
            "reason": f"strategy optimization requires a new consolidation target: {optimization.get('reason', 'avoid repeated target')}",
        }
    return base


def optimization_notes(optimization: dict[str, Any]) -> list[str]:
    if not optimization:
        return []
    policy = optimization.get("policy_adjustments") if isinstance(optimization.get("policy_adjustments"), dict) else {}
    notes: list[str] = []
    if policy.get("max_consecutive_polish_rounds") is not None:
        notes.append(f"Limit consecutive polish rounds to {policy.get('max_consecutive_polish_rounds')}.")
    if policy.get("require_distinct_target"):
        notes.append("Require the next generated goal to use a distinct target.")
    if policy.get("require_distinct_action_signature"):
        notes.append("Require the next generated goal to avoid repeating the same action signature.")
    if policy.get("require_value_note"):
        notes.append("Require an explicit value note before another auto-generated round.")
    for blocked_action in policy.get("blocked_goal_actions", []) if isinstance(policy.get("blocked_goal_actions"), list) else []:
        notes.append(f"Blocked goal action: {blocked_action}.")
    return notes


def generate_round_strategy(
    phase_path: str | Path = DEFAULT_PHASE_PATH,
    decision_path: str | Path = DEFAULT_DECISION_PATH,
    results_root: str | Path = DEFAULT_RESULTS_ROOT,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
    progress_path: str | Path = DEFAULT_PROGRESS_PATH,
    blueprint_status_path: str | Path = DEFAULT_BLUEPRINT_STATUS_PATH,
    strategy_optimization_path: str | Path = DEFAULT_STRATEGY_OPTIMIZATION_PATH,
    project_context: dict[str, str] | None = None,
    use_project_context: bool = True,
) -> dict[str, Any]:
    context = project_context if project_context is not None else (load_project_context() if use_project_context else {})
    force_context = project_context is not None
    phase_path = select_project_input_path(phase_path, DEFAULT_PHASE_PATH, context, "project_state", "CURRENT_PHASE.json", force=force_context)
    decision_path = select_project_input_path(decision_path, DEFAULT_DECISION_PATH, context, "project_decision", "DECISION_RESULT.json", force=force_context)
    results_root = select_project_input_path(results_root, DEFAULT_RESULTS_ROOT, context, "project_results", force=force_context)
    output_path = select_project_output_path(output_path, DEFAULT_OUTPUT_PATH, context, "project_state", "ROUND_STRATEGY.json", force=force_context)
    progress_path = select_project_input_path(progress_path, DEFAULT_PROGRESS_PATH, context, "project_state", "PROJECT_PROGRESS.json", force=force_context)
    blueprint_status_path = select_project_input_path(blueprint_status_path, DEFAULT_BLUEPRINT_STATUS_PATH, context, "project_state", "PROJECT_BLUEPRINT_STATUS.md", force=force_context)
    strategy_optimization_path = select_project_input_path(strategy_optimization_path, DEFAULT_STRATEGY_OPTIMIZATION_PATH, context, "project_state", "STRATEGY_OPTIMIZATION.json", force=force_context)

    phase_state = read_json(phase_path, default={})
    decision = read_json(decision_path, default={})
    progress = read_json(progress_path, default={})
    optimization = read_json(strategy_optimization_path, default={})
    blueprint_text = read_text(blueprint_status_path)
    latest_round_id, summary_text = latest_round_summary(results_root)
    phase = str(phase_state.get("phase") or "blueprint")
    decision_state = decision if isinstance(decision, dict) else {}
    base = strategy_for_phase(phase, decision_state, summary_text)
    if not decision_indicates_failure(decision_state, summary_text):
        progress_strategy = strategy_for_project_progress(progress if isinstance(progress, dict) else {}, blueprint_text)
        if progress_strategy is not None:
            base = progress_strategy
        base = apply_strategy_optimization(base, optimization if isinstance(optimization, dict) else {})
    optimization_state = optimization if isinstance(optimization, dict) else {}
    result = {
        **base,
        "phase": phase,
        "phase_confidence": phase_state.get("confidence", "unknown"),
        "latest_round_id": latest_round_id,
        "progress_snapshot": {
            "total_rounds": progress.get("total_rounds", 0) if isinstance(progress, dict) else 0,
            "accepted_rounds": progress.get("accepted_rounds", 0) if isinstance(progress, dict) else 0,
            "failed_rounds": progress.get("failed_rounds", 0) if isinstance(progress, dict) else 0,
            "blocked_rounds": progress.get("blocked_rounds", 0) if isinstance(progress, dict) else 0,
            "completed_capabilities": progress.get("completed_capabilities", []) if isinstance(progress, dict) else [],
        },
        "strategy_optimization": {
            "action": optimization_state.get("action", ""),
            "reason": optimization_state.get("reason", ""),
            "policy_adjustments": optimization_state.get("policy_adjustments", {}),
            "signals": optimization_state.get("signals", {}),
        },
        "forbidden_strategy_notes": build_forbidden_strategy_notes(phase) + optimization_notes(optimization_state),
        "inputs": {
            "phase_path": str(resolve_workspace_path(phase_path)),
            "decision_path": str(resolve_workspace_path(decision_path)),
            "results_root": str(resolve_workspace_path(results_root)),
            "progress_path": str(resolve_workspace_path(progress_path)),
            "blueprint_status_path": str(resolve_workspace_path(blueprint_status_path)),
            "strategy_optimization_path": str(resolve_workspace_path(strategy_optimization_path)),
        },
        "generated_at": now(),
    }
    write_json(output_path, result)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate ROUND_STRATEGY.json from project phase and decision state.")
    parser.add_argument("--phase-path", default=str(DEFAULT_PHASE_PATH))
    parser.add_argument("--decision-path", default=str(DEFAULT_DECISION_PATH))
    parser.add_argument("--results-root", default=str(DEFAULT_RESULTS_ROOT))
    parser.add_argument("--output-path", default=str(DEFAULT_OUTPUT_PATH))
    parser.add_argument("--progress-path", default=str(DEFAULT_PROGRESS_PATH))
    parser.add_argument("--blueprint-status-path", default=str(DEFAULT_BLUEPRINT_STATUS_PATH))
    parser.add_argument("--strategy-optimization-path", default=str(DEFAULT_STRATEGY_OPTIMIZATION_PATH))
    args = parser.parse_args()

    result = generate_round_strategy(
        phase_path=args.phase_path,
        decision_path=args.decision_path,
        results_root=args.results_root,
        output_path=args.output_path,
        progress_path=args.progress_path,
        blueprint_status_path=args.blueprint_status_path,
        strategy_optimization_path=args.strategy_optimization_path,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
