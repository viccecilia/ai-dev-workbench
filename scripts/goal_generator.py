from __future__ import annotations

import argparse
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_QUEUE_PATH = ROOT / "workbench_execution_queue" / "queue.json"
DEFAULT_SCHEMA_PATH = ROOT / "runtime" / "goal_state" / "goal_generation_schema.json"
DEFAULT_GOAL_PATH = ROOT / "runtime" / "goal_state" / "NEXT_GOAL.md"
DEFAULT_REPORT_PATH = ROOT / "runtime" / "goal_state" / "GOAL_GENERATION_RESULT.json"
DEFAULT_RESULTS_ROOT = ROOT / "runtime" / "results"
DEFAULT_VERIFICATION_ROOT = ROOT / "runtime" / "verification"
DEFAULT_PHASE_PATH = ROOT / "runtime" / "project_state" / "CURRENT_PHASE.json"
DEFAULT_STRATEGY_PATH = ROOT / "runtime" / "project_state" / "ROUND_STRATEGY.json"
DEFAULT_DECISION_PATH = ROOT / "runtime" / "project_state" / "DECISION_RESULT.json"
DEFAULT_BLUEPRINT_STATUS_PATH = ROOT / "runtime" / "project_state" / "PROJECT_BLUEPRINT_STATUS.md"

DANGEROUS_ACTIONS = {"shell_command", "arbitrary_python", "delete_file", "network_request", "database_write"}
DEFAULT_FORBIDDEN_SCOPE = ["scripts/", "ui/", "runtime/kernel/", "*.db"]


def resolve_workspace_path(path: str | Path) -> Path:
    value = Path(path)
    return value if value.is_absolute() else ROOT / value


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def read_json(path: str | Path, default: Any | None = None) -> Any:
    target = resolve_workspace_path(path)
    if not target.exists():
        return {} if default is None else default
    return json.loads(target.read_text(encoding="utf-8"))


def read_text(path: str | Path) -> str:
    target = resolve_workspace_path(path)
    if not target.exists():
        return ""
    return target.read_text(encoding="utf-8", errors="replace")


def write_json(path: str | Path, data: dict[str, Any]) -> None:
    target = resolve_workspace_path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def write_text(path: str | Path, text: str) -> None:
    target = resolve_workspace_path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


def round_id_of(round_item: dict[str, Any]) -> str:
    return str(round_item.get("round_id") or round_item.get("id") or "")


def numeric_suffix(value: str, default: int = 1) -> int:
    match = re.search(r"(\d+)$", value)
    return int(match.group(1)) if match else default


def next_goal_number(source_round_id: str, queue_rounds: list[dict[str, Any]]) -> int:
    source_number = numeric_suffix(source_round_id, default=0)
    queue_number = len(queue_rounds) + 1
    return max(source_number + 1, queue_number, 1)


def load_schema(schema_path: str | Path = DEFAULT_SCHEMA_PATH) -> dict[str, Any]:
    schema = read_json(schema_path, default={})
    if not isinstance(schema, dict):
        return {}
    return schema


def validate_schema_for_generation(schema: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if schema.get("supported_goal_types") != ["local_action"]:
        errors.append("goal generation schema must only support local_action")

    allowed = set(schema.get("allowed_actions") or [])
    forbidden = set(schema.get("forbidden_actions") or [])
    dangerous_allowed = sorted(DANGEROUS_ACTIONS & allowed)
    if dangerous_allowed:
        errors.append(f"dangerous actions are allowed by schema: {', '.join(dangerous_allowed)}")
    missing_forbidden = sorted(DANGEROUS_ACTIONS - forbidden)
    if missing_forbidden:
        errors.append(f"dangerous actions missing from forbidden list: {', '.join(missing_forbidden)}")

    safe_scopes = schema.get("safe_target_scopes") or []
    if "runtime/test_creation/" not in safe_scopes:
        errors.append("schema must include runtime/test_creation/ as a safe target scope")
    return errors


def select_source_round(queue: dict[str, Any]) -> dict[str, Any]:
    rounds = queue.get("rounds") or []
    if not isinstance(rounds, list):
        return {}
    for item in reversed(rounds):
        if isinstance(item, dict) and str(item.get("status")) in {"accepted", "failed", "blocked"}:
            return item
    return {}


def build_goal_text(goal: dict[str, Any]) -> str:
    allowed_actions = "\n".join(f"- {item}" for item in goal["allowed_actions"])
    forbidden_scope = "\n".join(f"- {item}" for item in goal["forbidden_scope"])
    expected_output = "\n".join(f"- {item}" for item in goal["expected_output"])
    acceptance = "\n".join(f"- {item}" for item in goal["acceptance_criteria"])
    optional_lines = []
    if goal.get("reason"):
        optional_lines.append(f"Reason: {goal['reason']}")
    if goal.get("failure_type"):
        optional_lines.append(f"Failure Type: {goal['failure_type']}")
    optional_block = "\n".join(optional_lines)
    if optional_block:
        optional_block = f"{optional_block}\n"
    return f"""Goal ID: {goal["goal_id"]}
Goal Name: {goal["goal_name"]}
Goal Type: {goal["goal_type"]}
{optional_block}Action Hint: {goal["action_hint"]}
Expected Action Type: {goal["expected_action_type"]}
Target Scope: {goal["target_scope"]}
Allowed Actions:
{allowed_actions}
Forbidden Scope:
{forbidden_scope}
Expected Output:
{expected_output}
Acceptance Criteria:
{acceptance}
"""


def latest_changed_file(source_round: dict[str, Any], results_root: str | Path = DEFAULT_RESULTS_ROOT) -> str:
    source_round_id = round_id_of(source_round)
    if not source_round_id:
        return ""
    result = read_json(resolve_workspace_path(results_root) / source_round_id / "RESULT.json", default={})
    for item in result.get("files_changed") or []:
        candidate = str(item).replace("\\", "/")
        if candidate.startswith("runtime/test_creation/"):
            return candidate
    return ""


def target_from_decision(decision_state: dict[str, Any], source_round: dict[str, Any], results_root: str | Path) -> str:
    for key in ["target_path", "expected_output", "repair_target"]:
        value = decision_state.get(key)
        if isinstance(value, str) and value.replace("\\", "/").startswith("runtime/test_creation/"):
            return value.replace("\\", "/")
    return latest_changed_file(source_round, results_root=results_root)


def parse_blueprint_status(text: str) -> dict[str, str]:
    result = {
        "phase": "",
        "strategy": "",
        "current_layer": "",
        "next_recommendation": "",
    }
    current_section = ""
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if line.startswith("## "):
            current_section = line[3:].strip().lower()
            continue
        if line.startswith("- phase:"):
            result["phase"] = line.split(":", 1)[1].strip().strip("`")
        elif line.startswith("- strategy:"):
            result["strategy"] = line.split(":", 1)[1].strip().strip("`")
        elif current_section == "current layer" and line and not line.startswith("#"):
            result["current_layer"] = line
        elif current_section == "next recommendation" and line.startswith("- decision:"):
            result["next_recommendation"] = line.split(":", 1)[1].strip().strip("`")
    return result


def blueprint_strategy_state(blueprint: dict[str, str]) -> dict[str, str]:
    decision = str(blueprint.get("next_recommendation") or "").lower()
    layer = str(blueprint.get("current_layer") or "").lower()
    strategy = str(blueprint.get("strategy") or "").lower()
    phase = str(blueprint.get("phase") or "").lower()

    if decision in {"fix", "repair", "refinement"} or "recovery" in layer or strategy == "refinement":
        return {
            "strategy": "refinement",
            "next_round_type": "FIX_ROUND",
            "reason": "blueprint_single_source_of_truth",
        }
    if (
        decision in {"expand", "expansion", "expansion_safe", "safe_expansion"}
        or "execution automation" in layer
        or strategy in {"expansion", "expansion_safe", "safe_expansion"}
    ):
        return {
            "strategy": "expansion_safe" if "safe" in decision or "safe" in strategy else "expansion",
            "next_round_type": "EXPANSION_SAFE_ROUND" if "safe" in decision or "safe" in strategy else "EXPANSION_ROUND",
            "reason": "blueprint_single_source_of_truth",
        }
    if decision in {"polish", "stabilize"} or "stabilization" in layer or strategy == "polish" or phase == "stabilization":
        return {
            "strategy": "polish",
            "next_round_type": "POLISH_ROUND",
            "reason": "blueprint_single_source_of_truth",
        }
    if phase == "execution":
        return {
            "strategy": "expansion",
            "next_round_type": "EXPANSION_ROUND",
            "reason": "blueprint_single_source_of_truth",
        }
    if decision == "pause":
        return {
            "strategy": "planning",
            "next_round_type": "BLUEPRINT_ROUND",
            "reason": "blueprint_single_source_of_truth",
        }
    return {}


def strategy_redirect_state(strategy_state: dict[str, Any]) -> dict[str, str]:
    if not isinstance(strategy_state, dict):
        return {}
    strategy = str(strategy_state.get("strategy") or "").lower()
    round_type = str(strategy_state.get("next_round_type") or "").upper()
    optimization = strategy_state.get("strategy_optimization") if isinstance(strategy_state.get("strategy_optimization"), dict) else {}
    optimization_action = str(optimization.get("action") or "").lower()
    optimization_policy = optimization.get("policy_adjustments") if isinstance(optimization.get("policy_adjustments"), dict) else {}
    new_strategy = str(
        strategy_state.get("new_strategy")
        or optimization.get("new_strategy")
        or optimization_policy.get("new_strategy")
        or ""
    ).lower()

    if strategy in {"expansion_safe", "safe_expansion"} or round_type == "EXPANSION_SAFE_ROUND":
        return {
            "strategy": "expansion_safe",
            "next_round_type": "EXPANSION_SAFE_ROUND",
            "reason": "strategy_redirect_new_target",
        }
    if optimization_action == "redirect_execution" and new_strategy in {"expansion_safe", "safe_expansion"}:
        return {
            "strategy": "expansion_safe",
            "next_round_type": "EXPANSION_SAFE_ROUND",
            "reason": "strategy_redirect_new_target",
        }
    if strategy in {"consolidation_new_target", "new_target"} or round_type == "CONSOLIDATION_NEW_TARGET_ROUND":
        return {
            "strategy": "consolidation_new_target",
            "next_round_type": "CONSOLIDATION_NEW_TARGET_ROUND",
            "reason": "strategy_redirect_new_target",
        }
    return {}


def should_read_blueprint(queue_path: str | Path, blueprint_status_path: str | Path) -> bool:
    blueprint_path = resolve_workspace_path(blueprint_status_path)
    queue = resolve_workspace_path(queue_path)
    default_blueprint = resolve_workspace_path(DEFAULT_BLUEPRINT_STATUS_PATH)
    default_queue = resolve_workspace_path(DEFAULT_QUEUE_PATH)
    if blueprint_path != default_blueprint:
        return True
    return queue == default_queue


def accepted_extension_goal(source_round: dict[str, Any], queue_rounds: list[dict[str, Any]]) -> dict[str, Any]:
    source_round_id = round_id_of(source_round) or "ROUND-UNKNOWN"
    number = next_goal_number(source_round_id, queue_rounds)
    goal_id = f"GOAL-AUTO-{number:03d}"
    output = f"runtime/test_creation/round_auto_{number:03d}_marker.txt"
    return {
        "reason": "previous_round_accepted",
        "source_round_id": source_round_id,
        "goal_id": goal_id,
        "goal_name": f"Add a new safe generated marker after {source_round_id}",
        "goal_type": "local_action",
        "action_hint": "add new isolated local artifact under runtime/test_creation.",
        "expected_action_type": "write_file",
        "target_scope": "runtime/test_creation/",
        "allowed_actions": ["write_file"],
        "forbidden_scope": DEFAULT_FORBIDDEN_SCOPE,
        "expected_output": [output],
        "acceptance_criteria": [
            "marker file exists",
            f"marker file contains {goal_id}",
        ],
    }


def new_target_goal(source_round: dict[str, Any], queue_rounds: list[dict[str, Any]]) -> dict[str, Any]:
    source_round_id = round_id_of(source_round) or "ROUND-UNKNOWN"
    number = next_goal_number(source_round_id, queue_rounds)
    goal_id = f"GOAL-NEW-TARGET-{number:03d}"
    output = f"runtime/test_creation/round_auto_new_target_{number:03d}.txt"
    return {
        "reason": "strategy_redirect_new_target",
        "source_round_id": source_round_id,
        "goal_id": goal_id,
        "goal_name": f"Create a new safe target after {source_round_id}",
        "goal_type": "local_action",
        "action_hint": "redirect execution to a new isolated local artifact after repeated low-value polish.",
        "expected_action_type": "write_file",
        "target_scope": "runtime/test_creation/",
        "allowed_actions": ["write_file"],
        "forbidden_scope": DEFAULT_FORBIDDEN_SCOPE,
        "expected_output": [output],
        "acceptance_criteria": [
            "new target file exists",
            f"new target file contains {goal_id}",
            "new target path does not reuse the previous polish marker",
        ],
    }


def fix_goal_from_decision(
    source_round: dict[str, Any],
    queue_rounds: list[dict[str, Any]],
    decision_state: dict[str, Any],
    results_root: str | Path = DEFAULT_RESULTS_ROOT,
) -> dict[str, Any]:
    source_round_id = round_id_of(source_round) or str(decision_state.get("round_id") or "ROUND-UNKNOWN")
    number = next_goal_number(source_round_id, queue_rounds)
    failure_type = str(decision_state.get("failure_type") or "unknown_failure")
    goal_id = f"GOAL-FIX-{number:03d}"
    fallback_output = f"runtime/test_creation/round_fix_{number:03d}_marker.txt"
    target = target_from_decision(decision_state, source_round, results_root=results_root) or fallback_output

    action_by_failure = {
        "content_mismatch": {
            "expected_action_type": "append_file",
            "allowed_actions": ["append_file"],
            "action_hint": "append corrective content to repair a content mismatch.",
            "goal_name": f"Fix content mismatch from {source_round_id}",
            "acceptance": "target content includes corrective fix marker",
        },
        "missing_output": {
            "expected_action_type": "write_file",
            "allowed_actions": ["write_file"],
            "action_hint": "rebuild missing safe output file.",
            "goal_name": f"Rebuild missing output from {source_round_id}",
            "acceptance": "missing output file is rebuilt",
        },
        "partial_execution": {
            "expected_action_type": "append_file",
            "allowed_actions": ["append_file"],
            "action_hint": "re-run or complete the missing safe action output.",
            "goal_name": f"Complete partial execution from {source_round_id}",
            "acceptance": "previously missing action output is completed",
        },
        "json_mismatch": {
            "expected_action_type": "update_json_value",
            "allowed_actions": ["update_json_value"],
            "action_hint": "update JSON value to match expected verification state.",
            "goal_name": f"Fix JSON mismatch from {source_round_id}",
            "acceptance": "JSON value matches expected repair state",
        },
    }
    config = action_by_failure.get(
        failure_type,
        {
            "expected_action_type": "append_file",
            "allowed_actions": ["append_file"],
            "action_hint": "apply a safe generic repair to the failed local artifact.",
            "goal_name": f"Repair failed round {source_round_id}",
            "acceptance": "repair marker is present",
        },
    )

    if failure_type == "missing_output" and target == "":
        target = fallback_output
    if failure_type == "json_mismatch" and not target.endswith(".json"):
        target = f"runtime/test_creation/round_fix_{number:03d}.json"

    return {
        "reason": "decision_retry_with_fix",
        "failure_type": failure_type,
        "source_round_id": source_round_id,
        "goal_id": goal_id,
        "goal_name": config["goal_name"],
        "goal_type": "local_action",
        "action_hint": config["action_hint"],
        "expected_action_type": config["expected_action_type"],
        "target_scope": "runtime/test_creation/",
        "allowed_actions": config["allowed_actions"],
        "forbidden_scope": DEFAULT_FORBIDDEN_SCOPE,
        "expected_output": [target],
        "acceptance_criteria": [
            config["acceptance"],
            f"fix goal references {source_round_id}",
            f"failure type is {failure_type}",
        ],
    }


def repair_goal(
    source_round: dict[str, Any],
    queue_rounds: list[dict[str, Any]],
    reason: str | None = None,
    results_root: str | Path = DEFAULT_RESULTS_ROOT,
    strategy_refinement: bool = False,
) -> dict[str, Any]:
    source_round_id = round_id_of(source_round) or "ROUND-UNKNOWN"
    status = str(source_round.get("status") or "blocked")
    number = next_goal_number(source_round_id, queue_rounds)
    goal_id = f"GOAL-REPAIR-{number:03d}"
    existing_output = latest_changed_file(source_round, results_root=results_root)
    output = existing_output if strategy_refinement and existing_output else f"runtime/test_creation/round_repair_{number:03d}_marker.txt"
    allowed_actions = ["append_file", "update_json_value"] if strategy_refinement else ["write_file"]
    expected_action_type = "append_file" if strategy_refinement else "write_file"
    action_hint = (
        "update existing safe artifact to refine or repair the previous accepted round."
        if strategy_refinement
        else "add safe repair evidence artifact for a failed or blocked round."
    )
    return {
        "reason": reason or f"previous_round_{status}",
        "source_round_id": source_round_id,
        "goal_id": goal_id,
        "goal_name": f"Update existing safe evidence for {source_round_id}" if strategy_refinement else f"Repair {status} round {source_round_id} with a safe evidence marker",
        "goal_type": "local_action",
        "action_hint": action_hint,
        "expected_action_type": expected_action_type,
        "target_scope": "runtime/test_creation/",
        "allowed_actions": allowed_actions,
        "forbidden_scope": DEFAULT_FORBIDDEN_SCOPE,
        "expected_output": [output],
        "acceptance_criteria": [
            "repair marker file exists",
            f"repair marker file contains {goal_id}",
            f"repair goal references {source_round_id}",
        ],
    }


def stabilization_goal(
    source_round: dict[str, Any],
    queue_rounds: list[dict[str, Any]],
    results_root: str | Path = DEFAULT_RESULTS_ROOT,
) -> dict[str, Any]:
    source_round_id = round_id_of(source_round) or "ROUND-UNKNOWN"
    number = next_goal_number(source_round_id, queue_rounds)
    goal_id = f"GOAL-POLISH-{number:03d}"
    output = latest_changed_file(source_round, results_root=results_root) or f"runtime/test_creation/round_polish_{number:03d}_marker.txt"
    return {
        "reason": "strategy_stabilization",
        "source_round_id": source_round_id,
        "goal_id": goal_id,
        "goal_name": f"Polish and verify stable artifact after {source_round_id}",
        "goal_type": "local_action",
        "action_hint": "polish or verify existing safe artifact with a lightweight appended note.",
        "expected_action_type": "append_file",
        "target_scope": "runtime/test_creation/",
        "allowed_actions": ["append_file"],
        "forbidden_scope": DEFAULT_FORBIDDEN_SCOPE,
        "expected_output": [output],
        "acceptance_criteria": [
            "polish marker file exists",
            f"polish marker file contains {goal_id}",
            "no expansion action was generated",
        ],
    }


def select_goal_by_blueprint(
    source_round: dict[str, Any],
    queue_rounds: list[dict[str, Any]],
    blueprint_state: dict[str, str],
    strategy_state: dict[str, Any] | None = None,
    results_root: str | Path = DEFAULT_RESULTS_ROOT,
) -> dict[str, Any]:
    status = str(source_round.get("status") or "")
    redirect_decision = strategy_redirect_state(strategy_state or {})
    blueprint_decision = blueprint_strategy_state(blueprint_state)
    active_decision = redirect_decision or blueprint_decision
    strategy = str(active_decision.get("strategy") or "").lower()
    next_round_type = str(active_decision.get("next_round_type") or "").upper()

    if status != "accepted":
        return repair_goal(source_round, queue_rounds)
    if strategy in {"expansion_safe", "safe_expansion", "consolidation_new_target"} or next_round_type in {
        "EXPANSION_SAFE_ROUND",
        "CONSOLIDATION_NEW_TARGET_ROUND",
    }:
        return new_target_goal(source_round, queue_rounds)
    if strategy == "refinement" or next_round_type == "FIX_ROUND":
        return repair_goal(source_round, queue_rounds, reason="strategy_refinement", results_root=results_root, strategy_refinement=True)
    if strategy == "polish" or strategy == "stabilization" or next_round_type == "POLISH_ROUND":
        return stabilization_goal(source_round, queue_rounds, results_root=results_root)
    return accepted_extension_goal(source_round, queue_rounds)


def validate_generated_goal(goal: dict[str, Any], schema: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if goal.get("goal_type") != "local_action":
        errors.append("generated goal_type must be local_action")
    if not str(goal.get("action_hint") or "").strip():
        errors.append("generated goal must include action_hint")
    if not str(goal.get("expected_action_type") or "").strip():
        errors.append("generated goal must include expected_action_type")
    allowed_actions = set(goal.get("allowed_actions") or [])
    if DANGEROUS_ACTIONS & allowed_actions:
        errors.append("generated goal contains a dangerous action")
    if not allowed_actions <= set(schema.get("allowed_actions") or []):
        errors.append("generated goal contains unsupported allowed actions")
    target_scope = str(goal.get("target_scope") or "")
    for output in goal.get("expected_output") or []:
        if not str(output).replace("\\", "/").startswith(target_scope.replace("\\", "/")):
            errors.append(f"expected output is outside target scope: {output}")
    return errors


def generate_goal_from_state(
    queue_path: str | Path = DEFAULT_QUEUE_PATH,
    schema_path: str | Path = DEFAULT_SCHEMA_PATH,
    goal_path: str | Path = DEFAULT_GOAL_PATH,
    report_path: str | Path = DEFAULT_REPORT_PATH,
    results_root: str | Path = DEFAULT_RESULTS_ROOT,
    verification_root: str | Path = DEFAULT_VERIFICATION_ROOT,
    phase_path: str | Path = DEFAULT_PHASE_PATH,
    strategy_path: str | Path = DEFAULT_STRATEGY_PATH,
    decision_path: str | Path = DEFAULT_DECISION_PATH,
    blueprint_status_path: str | Path = DEFAULT_BLUEPRINT_STATUS_PATH,
) -> dict[str, Any]:
    schema = load_schema(schema_path)
    errors = validate_schema_for_generation(schema)
    queue = read_json(queue_path, default={})
    strategy_state = read_json(strategy_path, default={})
    rounds = queue.get("rounds") if isinstance(queue, dict) else []
    rounds = rounds if isinstance(rounds, list) else []
    blueprint_state = parse_blueprint_status(read_text(blueprint_status_path)) if should_read_blueprint(queue_path, blueprint_status_path) else {}
    if not blueprint_strategy_state(blueprint_state):
        if not strategy_redirect_state(strategy_state if isinstance(strategy_state, dict) else {}):
            errors.append("PROJECT_BLUEPRINT_STATUS.md does not contain a supported Next Recommendation")
    source_round = select_source_round(queue if isinstance(queue, dict) else {})
    if not source_round:
        errors.append("no accepted, failed, or blocked source round found")

    if errors:
        result = {
            "passed": False,
            "errors": errors,
            "generated_goal": {},
            "goal_path": str(resolve_workspace_path(goal_path)),
        }
        write_json(report_path, result)
        return result

    goal = select_goal_by_blueprint(
        source_round,
        rounds,
        blueprint_state,
        strategy_state=strategy_state if isinstance(strategy_state, dict) else {},
        results_root=results_root,
    )
    validation_errors = validate_generated_goal(goal, schema)
    if validation_errors:
        result = {
            "passed": False,
            "errors": validation_errors,
            "generated_goal": goal,
            "goal_path": str(resolve_workspace_path(goal_path)),
        }
        write_json(report_path, result)
        return result

    write_text(goal_path, build_goal_text(goal))
    result = {
        "passed": True,
        "errors": [],
        "generated_at": now(),
        "generated_goal": goal,
        "goal_path": str(resolve_workspace_path(goal_path)),
        "source_paths": {
            "queue": str(resolve_workspace_path(queue_path)),
            "results": str(resolve_workspace_path(results_root)),
            "verification": str(resolve_workspace_path(verification_root)),
            "blueprint_status": str(resolve_workspace_path(blueprint_status_path)),
            "strategy": str(resolve_workspace_path(strategy_path)),
        },
        "blueprint": blueprint_state,
        "strategy_redirect": strategy_redirect_state(strategy_state if isinstance(strategy_state, dict) else {}),
    }
    write_json(report_path, result)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate NEXT_GOAL.md from Workbench runtime state.")
    parser.add_argument("--queue-path", default=str(DEFAULT_QUEUE_PATH))
    parser.add_argument("--schema-path", default=str(DEFAULT_SCHEMA_PATH))
    parser.add_argument("--goal-path", default=str(DEFAULT_GOAL_PATH))
    parser.add_argument("--report-path", default=str(DEFAULT_REPORT_PATH))
    parser.add_argument("--phase-path", default=str(DEFAULT_PHASE_PATH))
    parser.add_argument("--strategy-path", default=str(DEFAULT_STRATEGY_PATH))
    parser.add_argument("--decision-path", default=str(DEFAULT_DECISION_PATH))
    parser.add_argument("--blueprint-status-path", default=str(DEFAULT_BLUEPRINT_STATUS_PATH))
    args = parser.parse_args()

    result = generate_goal_from_state(
        queue_path=args.queue_path,
        schema_path=args.schema_path,
        goal_path=args.goal_path,
        report_path=args.report_path,
        phase_path=args.phase_path,
        strategy_path=args.strategy_path,
        decision_path=args.decision_path,
        blueprint_status_path=args.blueprint_status_path,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
