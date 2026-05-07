from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.round_queue_state import (
    DEFAULT_QUEUE_PATH,
    dependencies_satisfied,
    get_ready_rounds,
    load_queue,
    mark_round_status,
)
from scripts.round_queue_guard import build_next_allowed_action as build_gate_next_allowed_action
from scripts.round_queue_guard import evaluate_gate
from scripts.round_result_collector import collect_result
from scripts.local_safe_executor import DEFAULT_CONTENT as LOCAL_SAFE_DEFAULT_CONTENT
from scripts.local_verification_generator import generate_local_action_verification, generate_verification
from scripts.goal_generator import generate_goal_from_state
from scripts.goal_parser import parse_goal_file
from scripts.round_auto_generator import generate_round_from_goal
from scripts.round_summary_generator import generate_round_summary
from scripts.project_phase_detector import detect_project_phase
from scripts.round_strategy_engine import generate_round_strategy
from scripts.decision_engine import decide_from_verification
from scripts.project_progress_tracker import track_project_progress
from scripts.blueprint_sync_engine import sync_blueprint_status
from scripts.codex_task_package_builder import build_codex_task_package
from scripts.codex_cli_adapter import prepare_or_execute_codex
from scripts.codex_result_intake import intake_codex_result
from scripts.codex_verification_generator import generate_codex_verification
from scripts.codex_file_observer import write_after_changes, write_before_snapshot
from scripts.api_context_pack_builder import build_api_context_pack
from scripts.api_judgment_prompt_builder import build_api_judgment_prompt


DEFAULT_ITERATION_DIR = ROOT / "runtime" / "iteration_loop"
DEFAULT_CONTROL_PATH = DEFAULT_ITERATION_DIR / "RUNNER_CONTROL.json"
LOCAL_SAFE_DEFAULT_TARGET = ROOT / "runtime" / "test_creation" / "round_test_005_marker.txt"
DEFAULT_GOAL_STATE_DIR = ROOT / "runtime" / "goal_state"
DEFAULT_AUTO_LOOP_MAX_ROUNDS = 5
DEFAULT_CODEX_TASK_ROOT = ROOT / "runtime" / "codex_tasks"
DEFAULT_API_CONTEXT_DIR = ROOT / "runtime" / "api_context"


def refresh_project_control_state(
    queue_path: str | Path = DEFAULT_QUEUE_PATH,
    results_root: str | Path = ROOT / "runtime" / "results",
    project_state_dir: str | Path = ROOT / "runtime" / "project_state",
) -> dict[str, Any]:
    project_state_dir = _resolve_path(project_state_dir)
    current_phase_path = project_state_dir / "CURRENT_PHASE.json"
    project_progress_path = project_state_dir / "PROJECT_PROGRESS.json"
    blueprint_status_path = project_state_dir / "PROJECT_BLUEPRINT_STATUS.md"
    round_strategy_path = project_state_dir / "ROUND_STRATEGY.json"

    phase_detection = detect_project_phase(
        queue_path=queue_path,
        results_root=results_root,
        output_path=current_phase_path,
    )
    project_progress = track_project_progress(
        queue_path=queue_path,
        results_root=results_root,
        phase_path=current_phase_path,
        strategy_path=round_strategy_path,
        output_path=project_progress_path,
    )
    blueprint_status = sync_blueprint_status(
        progress_path=project_progress_path,
        results_root=results_root,
        output_path=blueprint_status_path,
    )
    strategy = generate_round_strategy(
        phase_path=current_phase_path,
        decision_path=project_state_dir / "DECISION_RESULT.json",
        results_root=results_root,
        output_path=round_strategy_path,
        progress_path=project_progress_path,
        blueprint_status_path=blueprint_status_path,
        strategy_optimization_path=project_state_dir / "STRATEGY_OPTIMIZATION.json",
    )
    return {
        "status": "project_control_refreshed",
        "phase_detection": phase_detection,
        "project_progress": project_progress,
        "blueprint_status": blueprint_status,
        "strategy": strategy,
    }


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


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def runner_control_path(iteration_dir: str | Path = DEFAULT_ITERATION_DIR) -> Path:
    return _resolve_path(iteration_dir) / "RUNNER_CONTROL.json"


def write_runner_control(action: str, iteration_dir: str | Path = DEFAULT_ITERATION_DIR) -> dict[str, Any]:
    result = {
        "status": "control_updated",
        "action": action,
        "updated_at": _now(),
        "note": "Runner control state only; queue status is not modified.",
    }
    _write_json(runner_control_path(iteration_dir), result)
    _write_json(_resolve_path(iteration_dir) / "AUTO_ADVANCE_RESULT.json", result)
    return result


def clear_runner_control(iteration_dir: str | Path = DEFAULT_ITERATION_DIR) -> dict[str, Any]:
    result = {
        "status": "control_cleared",
        "action": "clear",
        "updated_at": _now(),
        "note": "Runner control cleared before execution.",
    }
    _write_json(runner_control_path(iteration_dir), result)
    return result


def runner_control_action(iteration_dir: str | Path = DEFAULT_ITERATION_DIR) -> str:
    control = _read_json(runner_control_path(iteration_dir))
    action = str(control.get("action") or "").lower()
    return action if action in {"pause", "stop"} else ""


def run_api_judgment_only(
    round_id: str | None = None,
    queue_path: str | Path = DEFAULT_QUEUE_PATH,
    iteration_dir: str | Path = DEFAULT_ITERATION_DIR,
    results_root: str | Path = ROOT / "runtime" / "results",
    verification_dir: str | Path = ROOT / "runtime" / "verification",
    api_context_dir: str | Path | None = None,
) -> dict[str, Any]:
    iteration_dir = _resolve_path(iteration_dir)
    queue_path = _resolve_path(queue_path)
    results_root = _resolve_path(results_root)
    verification_dir = _resolve_path(verification_dir)
    api_context_dir = _resolve_path(api_context_dir) if api_context_dir is not None else iteration_dir.parent / "api_context"
    project_state_dir = iteration_dir.parent / "project_state"

    context_pack = build_api_context_pack(
        round_id=round_id,
        output_dir=api_context_dir,
        results_root=results_root,
        project_state_dir=project_state_dir,
        verification_dir=verification_dir,
        iteration_dir=iteration_dir,
        queue_path=queue_path,
    )
    prompt_result = build_api_judgment_prompt(
        context_pack_path=api_context_dir / "API_CONTEXT_PACK.json",
        output_path=api_context_dir / "API_JUDGMENT_PROMPT.md",
    )
    result = {
        "status": "api_judgment_only",
        "mode": "api_judgment_only",
        "dry_run": True,
        "round_id": context_pack.get("round_id", ""),
        "queue_path": str(queue_path),
        "context_pack_path": str(api_context_dir / "API_CONTEXT_PACK.json"),
        "context_pack_markdown_path": str(api_context_dir / "API_CONTEXT_PACK.md"),
        "judgment_prompt_path": str(api_context_dir / "API_JUDGMENT_PROMPT.md"),
        "prompt_result": prompt_result,
        "note": "Read-only API judgment side path; no queue mutation, no action execution, no real API call.",
    }
    write_auto_advance_result(iteration_dir, result)
    return result


def load_api_judgment_result(
    api_context_dir: str | Path | None = None,
) -> dict[str, Any]:
    api_context_dir = _resolve_path(api_context_dir) if api_context_dir is not None else DEFAULT_API_CONTEXT_DIR
    judgment_path = api_context_dir / "API_JUDGMENT_RESULT.json"
    if not judgment_path.exists():
        return {
            "status": "missing",
            "available": False,
            "blocked": False,
            "decision": "",
            "confidence": 0.0,
            "risk_level": "",
            "recommended_next_action": "",
            "path": str(judgment_path),
            "reason": "API_JUDGMENT_RESULT.json is missing; falling back to rule-based runner decision.",
        }

    judgment = _read_json(judgment_path)
    if "_read_error" in judgment:
        return {
            "status": "blocked",
            "available": False,
            "blocked": True,
            "decision": "",
            "confidence": 0.0,
            "risk_level": "",
            "recommended_next_action": "",
            "path": str(judgment_path),
            "error": judgment["_read_error"],
            "reason": "API_JUDGMENT_RESULT.json could not be parsed.",
        }

    return {
        "status": "loaded",
        "available": True,
        "blocked": False,
        "decision": str(judgment.get("decision") or ""),
        "confidence": judgment.get("confidence", 0.0),
        "risk_level": str(judgment.get("risk_level") or ""),
        "recommended_next_action": str(judgment.get("recommended_next_action") or ""),
        "path": str(judgment_path),
        "raw_result": judgment,
    }


API_DECISION_ACTION_MAP = {
    "continue": "start_next_ready_round",
    "retry": "retry_current_round",
    "supplement_task": "create_followup_task",
    "supplement_round": "create_followup_round",
    "stop": "stop_due_to_api_decision",
}


API_BLOCKED_GATE_ACTIONS = {
    "stop_due_to_scope_drift",
    "stop_due_to_failure",
    "stop_due_to_summary_quality",
}


def apply_api_decision(
    gate_decision: dict[str, Any],
    api_judgment: dict[str, Any],
) -> dict[str, Any]:
    result = dict(gate_decision)
    api_record = {
        "status": api_judgment.get("status", "missing"),
        "available": bool(api_judgment.get("available")),
        "blocked": bool(api_judgment.get("blocked")),
        "decision": str(api_judgment.get("decision") or ""),
        "recommended_next_action": str(api_judgment.get("recommended_next_action") or ""),
        "risk_level": str(api_judgment.get("risk_level") or ""),
        "confidence": api_judgment.get("confidence", 0.0),
    }
    result["api_judgment"] = api_record

    gate_action = str(result.get("next_allowed_action") or "")
    if gate_action in API_BLOCKED_GATE_ACTIONS:
        result["api_decision_applied"] = False
        result["api_decision_reason"] = f"Gate action {gate_action} has higher priority than API judgment."
        return result

    if result.get("gate_status") != "pass":
        result["api_decision_applied"] = False
        result["api_decision_reason"] = "Gate did not pass; API judgment cannot override Gate."
        return result

    if api_record["blocked"]:
        result["api_decision_applied"] = False
        result["api_decision_reason"] = "API judgment result is blocked."
        result["next_allowed_action"] = "request_human_decision"
        result["gate_status"] = "needs_human"
        reasons = list(result.get("reasons") or [])
        reasons.append("API_JUDGMENT_RESULT.json is invalid or blocked.")
        result["reasons"] = reasons
        return result

    decision = api_record["decision"]
    if not decision:
        result["api_decision_applied"] = False
        result["api_decision_reason"] = "No API decision available; keeping Gate action."
        return result

    if decision not in API_DECISION_ACTION_MAP:
        result["api_decision_applied"] = False
        result["api_decision_reason"] = f"Unknown API decision: {decision}"
        result["next_allowed_action"] = "request_human_decision"
        result["gate_status"] = "needs_human"
        reasons = list(result.get("reasons") or [])
        reasons.append(f"Unknown API decision: {decision}")
        result["reasons"] = reasons
        return result

    result["next_allowed_action"] = API_DECISION_ACTION_MAP[decision]
    result["api_decision_applied"] = True
    result["api_decision_reason"] = "API decision mapped to next_allowed_action after Gate pass."
    return result


def write_api_decision_log(
    round_id: str,
    api_decision_result: dict[str, Any],
    api_context_dir: str | Path = DEFAULT_API_CONTEXT_DIR,
) -> dict[str, Any]:
    api_context_dir = _resolve_path(api_context_dir)
    log_path = api_context_dir / "API_DECISION_LOG.json"
    existing = _read_json(log_path)
    entries = existing.get("entries") if isinstance(existing.get("entries"), list) else []
    api_judgment = api_decision_result.get("api_judgment") if isinstance(api_decision_result.get("api_judgment"), dict) else {}
    entry = {
        "round_id": round_id,
        "decision": str(api_judgment.get("decision") or ""),
        "confidence": api_judgment.get("confidence", 0.0),
        "risk_level": str(api_judgment.get("risk_level") or ""),
        "applied_action": str(api_decision_result.get("next_allowed_action") or ""),
        "api_decision_applied": bool(api_decision_result.get("api_decision_applied")),
        "timestamp": _now(),
    }
    entries.append(entry)
    output = {
        "status": "logged",
        "latest": entry,
        "entries": entries,
        "path": str(log_path),
    }
    _write_json(log_path, output)
    return output


def apply_api_judgment_after_gate(
    round_id: str,
    gate_decision: dict[str, Any],
    iteration_dir: str | Path = DEFAULT_ITERATION_DIR,
    api_context_dir: str | Path = DEFAULT_API_CONTEXT_DIR,
) -> dict[str, Any]:
    api_judgment = load_api_judgment_result(api_context_dir=api_context_dir)
    final_decision = apply_api_decision(gate_decision, api_judgment)
    decision_log = write_api_decision_log(round_id, final_decision, api_context_dir=api_context_dir)
    final_decision["api_decision_log"] = decision_log
    _write_text(_resolve_path(iteration_dir) / "NEXT_ALLOWED_ACTION.md", build_gate_next_allowed_action(final_decision))
    _write_json(ROOT / "runtime" / "verification" / "GATE_DECISION.json", final_decision)
    _write_json(ROOT / "runtime" / "results" / round_id / "GATE_DECISION.json", final_decision)
    return final_decision


def _extract_execution_task_id(round_item: dict[str, Any]) -> str:
    explicit = round_item.get("task_id") or round_item.get("execution_task_id")
    if explicit:
        return str(explicit)

    task_list = _read_package_file(round_item, "TASK_LIST.md")
    match = re.search(r"\b(TASK-[A-Z0-9_-]+)\b", task_list)
    if match:
        return match.group(1)

    return _round_id(round_item)


def write_execution_request(
    round_item: dict[str, Any],
    iteration_dir: str | Path = DEFAULT_ITERATION_DIR,
    prompt_path: str | Path | None = None,
    dry_run: bool = False,
) -> dict[str, Any]:
    iteration_dir = _resolve_path(iteration_dir)
    task_id = _extract_execution_task_id(round_item)
    execution_mode = _round_execution_mode(round_item)
    engine_module = {
        "local_safe": "scripts.local_safe_executor",
        "local_action": "scripts.local_action_executor",
        "codex": "scripts.codex_cli_adapter",
    }.get(execution_mode, "scripts.execution_engine_switch")
    request = {
        "round_id": _round_id(round_item),
        "task_id": task_id,
        "execution_mode": execution_mode,
        "prompt_path": str(prompt_path or (iteration_dir / "CODEX_TASK_BRIEF.md")),
        "engine_module": engine_module,
        "dry_run": dry_run,
        "status": "prepared",
    }
    if execution_mode == "local_action":
        request["action_package_path"] = _local_action_package_path(round_item)
    if execution_mode == "codex":
        request["codex_task_package_dir"] = str(DEFAULT_CODEX_TASK_ROOT / _round_id(round_item))
    _write_json(iteration_dir / "EXECUTION_REQUEST.json", request)
    return request


def build_execution_command(
    round_item: dict[str, Any],
    iteration_dir: str | Path = DEFAULT_ITERATION_DIR,
    engine: str | None = None,
    dry_run: bool = False,
) -> list[str]:
    iteration_dir = _resolve_path(iteration_dir)
    request = write_execution_request(
        round_item,
        iteration_dir=iteration_dir,
        prompt_path=iteration_dir / "CODEX_TASK_BRIEF.md",
        dry_run=dry_run,
    )
    command = [
        sys.executable,
        str(ROOT / "scripts" / "execution_engine_switch.py"),
        "--task",
        request["task_id"],
        "--prompt-path",
        request["prompt_path"],
    ]
    if engine:
        command.extend(["--engine", engine])
    return command


def _package_status(round_item: dict[str, Any]) -> dict[str, Any]:
    package_path = _round_package_path(round_item)
    if not package_path:
        return {}
    return _read_json(package_path / "STATUS.json")


def _round_execution_mode(round_item: dict[str, Any]) -> str:
    explicit = str(round_item.get("execution_mode") or "").strip().lower()
    if explicit:
        return explicit

    status_mode = str(_package_status(round_item).get("execution_mode") or "").strip().lower()
    if status_mode:
        return status_mode

    task_list = _read_package_file(round_item, "TASK_LIST.md").lower()
    if "execution_mode: local_action" in task_list or "local_action" in task_list or "local action" in task_list:
        return "local_action"
    if "execution_mode: codex" in task_list or "codex cli" in task_list or "codex execution" in task_list:
        return "codex"
    if "local_safe" in task_list or "local safe" in task_list:
        return "local_safe"

    return "execution_engine"


def _local_safe_target(round_item: dict[str, Any]) -> str:
    status = _package_status(round_item)
    raw_target = (
        round_item.get("local_safe_target")
        or round_item.get("output_path")
        or status.get("local_safe_target")
        or status.get("output_path")
        or str(LOCAL_SAFE_DEFAULT_TARGET.relative_to(ROOT))
    )
    return str(raw_target)


def _local_safe_content(round_item: dict[str, Any]) -> str:
    status = _package_status(round_item)
    return str(round_item.get("local_safe_content") or status.get("local_safe_content") or LOCAL_SAFE_DEFAULT_CONTENT)


def build_local_safe_command(
    round_item: dict[str, Any],
    execution_root: str | Path = ROOT / "runtime" / "execution_engine",
    observer_dir: str | Path = ROOT / "runtime" / "observer",
) -> list[str]:
    round_id = _round_id(round_item)
    task_id = _extract_execution_task_id(round_item)
    return [
        sys.executable,
        str(ROOT / "scripts" / "local_safe_executor.py"),
        "--round-id",
        round_id,
        "--task-id",
        task_id,
        "--output-path",
        _local_safe_target(round_item),
        "--content",
        _local_safe_content(round_item),
        "--execution-root",
        str(_resolve_path(execution_root)),
        "--observer-dir",
        str(_resolve_path(observer_dir)),
    ]


def _local_action_package_path(round_item: dict[str, Any]) -> str:
    status = _package_status(round_item)
    package_path = _round_package_path(round_item)
    default_path = package_path / "ACTION_PACKAGE.json" if package_path else ROOT / "workbench_execution_queue" / _round_id(round_item) / "ACTION_PACKAGE.json"
    raw_path = (
        round_item.get("action_package")
        or round_item.get("action_package_path")
        or status.get("action_package")
        or status.get("action_package_path")
        or default_path
    )
    return str(_resolve_path(raw_path))


def build_local_action_command(
    round_item: dict[str, Any],
    execution_root: str | Path = ROOT / "runtime" / "execution_engine",
    observer_dir: str | Path = ROOT / "runtime" / "observer",
) -> list[str]:
    return [
        sys.executable,
        str(ROOT / "scripts" / "local_action_executor.py"),
        "--package",
        _local_action_package_path(round_item),
        "--execution-root",
        str(_resolve_path(execution_root)),
        "--observer-dir",
        str(_resolve_path(observer_dir)),
    ]


def build_failure_injection_command(
    round_item: dict[str, Any],
    execution_root: str | Path = ROOT / "runtime" / "execution_engine",
    observer_dir: str | Path = ROOT / "runtime" / "observer",
) -> list[str]:
    return [
        sys.executable,
        str(ROOT / "scripts" / "failure_injector.py"),
        "--action-package",
        _local_action_package_path(round_item),
        "--failure-type",
        str(round_item.get("failure_type") or _package_status(round_item).get("failure_type") or "wrong_content"),
        "--execution-root",
        str(_resolve_path(execution_root)),
        "--observer-dir",
        str(_resolve_path(observer_dir)),
    ]


def run_failure_injection_execution(
    round_item: dict[str, Any],
    execution_root: str | Path = ROOT / "runtime" / "execution_engine",
    observer_dir: str | Path = ROOT / "runtime" / "observer",
) -> dict[str, Any]:
    command = build_failure_injection_command(
        round_item,
        execution_root=execution_root,
        observer_dir=observer_dir,
    )
    try:
        completed = subprocess.run(
            command,
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            timeout=60,
        )
    except Exception as exc:
        return {
            "status": "failure_injection_unavailable",
            "returncode": None,
            "execution_mode": "failure_injection",
            "command": command,
            "error": str(exc),
        }

    try:
        parsed = json.loads(completed.stdout) if completed.stdout.strip() else {}
    except json.JSONDecodeError:
        parsed = {"raw_stdout": completed.stdout}

    status = "failure_injection_completed" if completed.returncode == 0 else "failure_injection_failed"
    return {
        **parsed,
        "status": status,
        "execution_mode": "failure_injection",
        "returncode": completed.returncode,
        "stdout": completed.stdout,
        "stderr": completed.stderr,
        "command": command,
    }


def run_local_action_execution(
    round_item: dict[str, Any],
    execution_root: str | Path = ROOT / "runtime" / "execution_engine",
    observer_dir: str | Path = ROOT / "runtime" / "observer",
) -> dict[str, Any]:
    command = build_local_action_command(
        round_item,
        execution_root=execution_root,
        observer_dir=observer_dir,
    )
    try:
        completed = subprocess.run(
            command,
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            timeout=60,
        )
    except Exception as exc:
        return {
            "status": "local_action_unavailable",
            "returncode": None,
            "execution_mode": "local_action",
            "command": command,
            "error": str(exc),
        }

    parsed: dict[str, Any] = {}
    try:
        parsed = json.loads(completed.stdout) if completed.stdout.strip() else {}
    except json.JSONDecodeError:
        parsed = {"raw_stdout": completed.stdout}

    status = "local_action_completed" if completed.returncode == 0 else "local_action_failed"
    return {
        **parsed,
        "status": status,
        "returncode": completed.returncode,
        "execution_mode": "local_action",
        "command": command,
        "stdout": completed.stdout,
        "stderr": completed.stderr,
    }


def run_local_safe_execution(
    round_item: dict[str, Any],
    iteration_dir: str | Path = DEFAULT_ITERATION_DIR,
    execution_root: str | Path = ROOT / "runtime" / "execution_engine",
    observer_dir: str | Path = ROOT / "runtime" / "observer",
) -> dict[str, Any]:
    command = build_local_safe_command(
        round_item,
        execution_root=execution_root,
        observer_dir=observer_dir,
    )
    try:
        completed = subprocess.run(
            command,
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            timeout=60,
        )
    except Exception as exc:
        return {
            "status": "local_safe_unavailable",
            "returncode": None,
            "execution_mode": "local_safe",
            "command": command,
            "error": str(exc),
        }

    parsed: dict[str, Any] = {}
    try:
        parsed = json.loads(completed.stdout) if completed.stdout.strip() else {}
    except json.JSONDecodeError:
        parsed = {"raw_stdout": completed.stdout}

    status = "local_safe_completed" if completed.returncode == 0 else "local_safe_failed"
    return {
        **parsed,
        "status": status,
        "returncode": completed.returncode,
        "execution_mode": "local_safe",
        "command": command,
        "stdout": completed.stdout,
        "stderr": completed.stderr,
    }


def build_codex_task_package_for_round(
    round_item: dict[str, Any],
    codex_task_root: str | Path = DEFAULT_CODEX_TASK_ROOT,
) -> dict[str, Any]:
    round_id = _round_id(round_item)
    package_path = _round_package_path(round_item)
    try:
        return build_codex_task_package(
            round_id=round_id,
            round_dir=package_path,
            output_root=codex_task_root,
        )
    except Exception as exc:
        return {
            "status": "codex_task_package_failed",
            "round_id": round_id,
            "error": str(exc),
            "output_dir": str(_resolve_path(codex_task_root) / round_id),
        }


def run_codex_execution(
    round_item: dict[str, Any],
    dry_run: bool = False,
    codex_task_root: str | Path = DEFAULT_CODEX_TASK_ROOT,
) -> dict[str, Any]:
    round_id = _round_id(round_item)
    package_result = build_codex_task_package_for_round(round_item, codex_task_root=codex_task_root)
    if package_result.get("status") == "codex_task_package_failed":
        return {
            "status": "blocked",
            "execution_mode": "codex",
            "reason": "codex task package generation failed",
            "returncode": None,
            "package_result": package_result,
        }
    before_snapshot: dict[str, Any] = {}
    if not dry_run:
        before_snapshot = write_before_snapshot(round_id, codex_task_root=codex_task_root)
    adapter_result = prepare_or_execute_codex(
        round_id=round_id,
        dry_run=dry_run,
        execute=not dry_run,
        codex_task_root=codex_task_root,
    )
    after_changes: dict[str, Any] = {}
    if not dry_run:
        after_changes = write_after_changes(round_id, codex_task_root=codex_task_root)
    status = str(adapter_result.get("status") or "")
    returncode = adapter_result.get("execution_result", {}).get("returncode")
    if status == "blocked":
        normalized_status = "blocked"
    elif dry_run:
        normalized_status = "dry_run"
    else:
        normalized_status = "codex_execution_completed" if returncode == 0 else "codex_execution_failed"
    return {
        **adapter_result,
        "status": normalized_status,
        "execution_mode": "codex",
        "package_result": package_result,
        "before_snapshot": before_snapshot,
        "observer_changes": after_changes,
        "returncode": returncode,
    }


def maybe_intake_codex_result(
    round_item: dict[str, Any],
    results_root: str | Path = ROOT / "runtime" / "results",
) -> dict[str, Any]:
    if _round_execution_mode(round_item) != "codex":
        return {}
    return intake_codex_result(
        round_id=_round_id(round_item),
        codex_task_root=DEFAULT_CODEX_TASK_ROOT,
        results_root=results_root,
    )


def maybe_generate_codex_verification(
    round_item: dict[str, Any],
    results_root: str | Path = ROOT / "runtime" / "results",
    verification_dir: str | Path = ROOT / "runtime" / "verification",
    observer_path: str | Path = ROOT / "runtime" / "observer" / "LATEST_FILE_CHANGES.json",
) -> dict[str, Any]:
    if _round_execution_mode(round_item) != "codex":
        return {}
    round_id = _round_id(round_item)
    round_observer = DEFAULT_CODEX_TASK_ROOT / round_id / "codex_output" / "OBSERVER_FILE_CHANGES.json"
    selected_observer_path = round_observer if round_observer.exists() else _resolve_path(observer_path)
    return generate_codex_verification(
        round_id=round_id,
        results_root=results_root,
        codex_task_root=DEFAULT_CODEX_TASK_ROOT,
        verification_dir=verification_dir,
        observer_path=selected_observer_path,
    )


def run_execution_engine(
    round_item: dict[str, Any],
    iteration_dir: str | Path = DEFAULT_ITERATION_DIR,
    engine: str | None = None,
    timeout: int = 180,
    dry_run: bool = False,
) -> dict[str, Any]:
    command = build_execution_command(round_item, iteration_dir=iteration_dir, engine=engine, dry_run=dry_run)
    if dry_run:
        return {
            "status": "dry_run",
            "returncode": 0,
            "command": command,
            "stdout": "",
            "stderr": "",
        }
    try:
        completed = subprocess.run(
            command,
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except Exception as exc:
        return {
            "status": "execution_unavailable",
            "returncode": None,
            "command": command,
            "error": str(exc),
        }

    return {
        "status": "execution_called" if completed.returncode == 0 else "execution_failed",
        "returncode": completed.returncode,
        "command": command,
        "stdout": completed.stdout,
        "stderr": completed.stderr,
    }


def maybe_generate_local_verification(
    round_item: dict[str, Any],
    results_root: str | Path = ROOT / "runtime" / "results",
    verification_dir: str | Path = ROOT / "runtime" / "verification",
) -> dict[str, Any]:
    execution_mode = _round_execution_mode(round_item)
    if execution_mode in {"local_action", "failure_injection"}:
        return generate_local_action_verification(
            round_id=_round_id(round_item),
            action_package_path=_local_action_package_path(round_item),
            results_root=results_root,
            verification_dir=verification_dir,
        )
    if execution_mode != "local_safe":
        return {}
    return generate_verification(
        round_id=_round_id(round_item),
        marker_path=_local_safe_target(round_item),
        results_root=results_root,
        verification_dir=verification_dir,
    )


def collect_execution_status(
    round_id: str,
    task_id: str,
    results_root: str | Path = ROOT / "runtime" / "results",
) -> dict[str, Any]:
    results_root = _resolve_path(results_root)
    engine_result_path = ROOT / "runtime" / "execution_engine" / task_id / "execution_engine_result.json"
    round_result_path = results_root / round_id / "RESULT.json"
    return {
        "round_id": round_id,
        "task_id": task_id,
        "engine_result_path": str(engine_result_path),
        "engine_result_exists": engine_result_path.exists(),
        "engine_result": _read_json(engine_result_path),
        "round_result_path": str(round_result_path),
        "round_result_exists": round_result_path.exists(),
        "round_result": _read_json(round_result_path),
    }


def build_human_decision_action(round_id: str, reason: str) -> str:
    return f"""# Next Allowed Action

Round: `{round_id}`

Next Allowed Action: `request_human_decision`

## Reason

- {reason}
"""


def build_auto_advance_report(result: dict[str, Any]) -> str:
    history = result.get("history") or []
    history_lines = []
    for index, item in enumerate(history, start=1):
        phase = item.get("phase", "unknown")
        status = item.get("status") or item.get("gate_status") or "unknown"
        round_id = item.get("round_id", "")
        action = item.get("next_allowed_action", "")
        history_lines.append(f"{index}. `{phase}` round=`{round_id}` status=`{status}` action=`{action}`")

    if not history_lines:
        history_lines.append("- No history entries.")

    return f"""# AUTO ADVANCE RESULT

Status: `{result.get("status", "unknown")}`

Rounds Run: `{result.get("rounds_run", 0)}`

Max Rounds: `{result.get("max_rounds", "-")}`

Stop Reason: `{result.get("stop_reason") or result.get("reason") or "-"}`

Round: `{result.get("round_id", "")}`

## History

{chr(10).join(history_lines)}
"""


def write_auto_advance_result(iteration_dir: Path, result: dict[str, Any]) -> None:
    _write_json(iteration_dir / "AUTO_ADVANCE_RESULT.json", result)
    _write_text(iteration_dir / "AUTO_ADVANCE_RESULT.md", build_auto_advance_report(result))


def run_auto_goal_chain(
    queue_path: str | Path = DEFAULT_QUEUE_PATH,
    goal_state_dir: str | Path = DEFAULT_GOAL_STATE_DIR,
    project_state_dir: str | Path = ROOT / "runtime" / "project_state",
    queue_root: str | Path = ROOT / "workbench_execution_queue",
    results_root: str | Path = ROOT / "runtime" / "results",
    overwrite: bool = False,
) -> dict[str, Any]:
    goal_state_dir = _resolve_path(goal_state_dir)
    project_state_dir = _resolve_path(project_state_dir)
    queue_root = _resolve_path(queue_root)
    results_root = _resolve_path(results_root)
    next_goal_path = goal_state_dir / "NEXT_GOAL.md"
    parsed_goal_path = goal_state_dir / "PARSED_GOAL.json"
    goal_generation_report = goal_state_dir / "GOAL_GENERATION_RESULT.json"
    round_generation_report = goal_state_dir / "ROUND_AUTO_GENERATION_RESULT.json"
    current_phase_path = project_state_dir / "CURRENT_PHASE.json"
    round_strategy_path = project_state_dir / "ROUND_STRATEGY.json"
    project_progress_path = project_state_dir / "PROJECT_PROGRESS.json"
    blueprint_status_path = project_state_dir / "PROJECT_BLUEPRINT_STATUS.md"

    project_control = refresh_project_control_state(
        queue_path=queue_path,
        results_root=results_root,
        project_state_dir=project_state_dir,
    )
    phase_detection = project_control["phase_detection"]
    strategy = project_control["strategy"]

    generated_goal = generate_goal_from_state(
        queue_path=queue_path,
        goal_path=next_goal_path,
        report_path=goal_generation_report,
        phase_path=current_phase_path,
        strategy_path=round_strategy_path,
        decision_path=project_state_dir / "DECISION_RESULT.json",
        blueprint_status_path=project_state_dir / "PROJECT_BLUEPRINT_STATUS.md",
        results_root=results_root,
    )
    if not generated_goal.get("passed"):
        return {
            "status": "goal_generation_failed",
            "passed": False,
            "phase_detection": phase_detection,
            "strategy": strategy,
            "goal_generation": generated_goal,
        }

    parsed_goal = parse_goal_file(goal_path=next_goal_path, output_path=parsed_goal_path)
    if not parsed_goal.get("passed"):
        return {
            "status": "goal_parse_failed",
            "passed": False,
            "phase_detection": phase_detection,
            "strategy": strategy,
            "goal_generation": generated_goal,
            "parsed_goal": parsed_goal,
        }

    round_generation = generate_round_from_goal(
        parsed_goal_path=parsed_goal_path,
        queue_root=queue_root,
        queue_path=queue_path,
        report_path=round_generation_report,
        strategy_path=round_strategy_path,
        results_root=results_root,
        overwrite=overwrite,
    )
    if not round_generation.get("passed"):
        return {
            "status": "round_generation_failed",
            "passed": False,
            "phase_detection": phase_detection,
            "strategy": strategy,
            "goal_generation": generated_goal,
            "parsed_goal": parsed_goal,
            "round_generation": round_generation,
        }

    return {
        "status": "round_generated",
        "passed": True,
        "phase_detection": phase_detection,
        "project_progress": project_control["project_progress"],
        "blueprint_status": project_control["blueprint_status"],
        "strategy": strategy,
        "goal_generation": generated_goal,
        "parsed_goal": parsed_goal,
        "round_generation": round_generation,
    }


def run_recovery_chain(
    failed_round_id: str,
    queue_path: str | Path,
    iteration_dir: str | Path,
    queue_root: str | Path,
    results_root: str | Path,
    verification_dir: str | Path,
    project_state_dir: str | Path,
) -> dict[str, Any]:
    project_state_dir = _resolve_path(project_state_dir)
    decision_path = project_state_dir / "DECISION_RESULT.json"
    summary_path = _resolve_path(results_root) / failed_round_id / "ROUND_SUMMARY.md"
    decision = decide_from_verification(
        verification_path=_resolve_path(verification_dir) / "VERIFICATION_RESULT.json",
        round_summary_path=summary_path,
        output_path=decision_path,
    )
    if decision.get("decision") != "retry_with_fix":
        return {
            "status": "no_recovery",
            "passed": False,
            "decision": decision,
        }

    auto_goal_result = run_auto_goal_chain(
        queue_path=queue_path,
        goal_state_dir=_resolve_path(iteration_dir).parent / "goal_state",
        project_state_dir=project_state_dir,
        queue_root=queue_root,
        results_root=results_root,
        overwrite=False,
    )
    return {
        "status": "fix_round_generated" if auto_goal_result.get("passed") else "fix_round_generation_failed",
        "passed": bool(auto_goal_result.get("passed")),
        "decision": decision,
        "auto_goal_result": auto_goal_result,
    }


def _round_package_path(round_item: dict[str, Any]) -> Path | None:
    raw_path = round_item.get("path")
    if not raw_path:
        return None
    return _resolve_path(str(raw_path))


def _read_package_file(round_item: dict[str, Any], filename: str) -> str:
    package_path = _round_package_path(round_item)
    if not package_path:
        return ""
    return _read_text(package_path / filename)


def _round_id(round_item: dict[str, Any]) -> str:
    return str(round_item.get("id") or round_item.get("round_id") or round_item.get("name") or "")


def build_current_round(round_item: dict[str, Any]) -> dict[str, Any]:
    round_id = _round_id(round_item)
    return {
        "round_id": round_id,
        "id": round_id,
        "status": "running",
        "path": round_item.get("path", ""),
        "depends_on": round_item.get("depends_on", round_item.get("dependency", [])),
        "updated_at": round_item.get("updated_at", ""),
    }


def build_next_allowed_action(round_item: dict[str, Any]) -> str:
    round_id = _round_id(round_item)
    return f"""# Next Allowed Action

Round: `{round_id}`

Status: `running`

Allowed action:

```text
Codex may execute this round using CODEX_TASK_BRIEF.md.
Workbench must import and verify the result before another round can start.
```
"""


def build_codex_task_brief(round_item: dict[str, Any]) -> str:
    round_id = _round_id(round_item)
    goal = _read_package_file(round_item, "ROUND_GOAL.md") or "(No ROUND_GOAL.md found.)"
    tasks = _read_package_file(round_item, "TASK_LIST.md") or "(No TASK_LIST.md found.)"
    allowed = _read_package_file(round_item, "ALLOWED_SCOPE.md") or "(No ALLOWED_SCOPE.md found.)"
    forbidden = _read_package_file(round_item, "FORBIDDEN_SCOPE.md") or "(No FORBIDDEN_SCOPE.md found.)"
    verification = _read_package_file(round_item, "VERIFICATION_PLAN.md") or "(No VERIFICATION_PLAN.md found.)"
    acceptance = _read_package_file(round_item, "ACCEPTANCE_CRITERIA.md") or "(No ACCEPTANCE_CRITERIA.md found.)"

    return f"""# Codex Task Brief

Round: `{round_id}`

## Round Goal

{goal}

## Tasks

{tasks}

## Allowed Scope

{allowed}

## Forbidden Scope

{forbidden}

## Verification Plan

{verification}

## Acceptance Criteria

{acceptance}

## Required Output

Codex should write or update:

```text
runtime/results/{round_id}/RESULT.json
runtime/results/{round_id}/PATCH_SUMMARY.md
runtime/results/{round_id}/CONCLUSION.md
runtime/results/{round_id}/TEST_OUTPUT.md
```
"""


def run_once(
    queue_path: str | Path = DEFAULT_QUEUE_PATH,
    iteration_dir: str | Path = DEFAULT_ITERATION_DIR,
    results_root: str | Path = ROOT / "runtime" / "results",
    execution_root: str | Path = ROOT / "runtime" / "execution_engine",
    verification_dir: str | Path = ROOT / "runtime" / "verification",
    observer_dir: str | Path = ROOT / "runtime" / "observer",
    api_context_dir: str | Path = DEFAULT_API_CONTEXT_DIR,
    mode: str = "prepare_only",
    engine: str | None = None,
    gate_after_execute: bool = True,
    dry_run: bool = False,
    auto_goal: bool = False,
    target_round_id: str = "",
) -> dict[str, Any]:
    queue_path = _resolve_path(queue_path)
    iteration_dir = _resolve_path(iteration_dir)
    results_root = _resolve_path(results_root)
    execution_root = _resolve_path(execution_root)
    verification_dir = _resolve_path(verification_dir)
    observer_dir = _resolve_path(observer_dir)
    api_context_dir = _resolve_path(api_context_dir)

    control_action = runner_control_action(iteration_dir)
    if control_action:
        return {
            "status": "idle",
            "mode": mode,
            "dry_run": dry_run,
            "reason": f"runner_{control_action}",
            "control_action": control_action,
            "round_id": "",
            "queue_path": str(queue_path),
        }

    reconciled_running_rounds = reconcile_completed_running_rounds(
        queue_path=queue_path,
        iteration_dir=iteration_dir,
        results_root=results_root,
    )
    queue = load_queue(queue_path)
    ready_rounds = get_ready_rounds(data=queue)
    target_round_id = str(target_round_id or "").strip()

    if target_round_id:
        target_item = next((item for item in queue.get("rounds", []) if _round_id(item) == target_round_id), None)
        if not target_item:
            result = {
                "status": "idle",
                "mode": mode,
                "dry_run": dry_run,
                "reason": "target_round_not_found",
                "round_id": target_round_id,
                "queue_path": str(queue_path),
                "reconciled_running_rounds": reconciled_running_rounds,
            }
            write_auto_advance_result(iteration_dir, result)
            return result
        target_status = str(target_item.get("status", "")).lower()
        if target_status == "ready":
            round_item = target_item
            round_id = _round_id(round_item)
        elif mode == "execute" and target_status == "running":
            round_item = target_item
            round_id = _round_id(round_item)
        else:
            result = {
                "status": "idle",
                "mode": mode,
                "dry_run": dry_run,
                "reason": "target_round_not_ready",
                "round_id": target_round_id,
                "target_status": target_status,
                "queue_path": str(queue_path),
                "reconciled_running_rounds": reconciled_running_rounds,
            }
            write_auto_advance_result(iteration_dir, result)
            return result
    elif not ready_rounds:
        current_round_id = str(queue.get("current_round") or "")
        running_round = next(
            (
                item
                for item in queue.get("rounds", [])
                if _round_id(item) == current_round_id and str(item.get("status", "")).lower() == "running"
            ),
            None,
        )
        if mode == "execute" and running_round:
            round_item = running_round
            round_id = _round_id(round_item)
        else:
            result = {
                "status": "idle",
                "mode": mode,
                "dry_run": dry_run,
                "reason": "no_ready_round",
                "round_id": "",
                "queue_path": str(queue_path),
                "reconciled_running_rounds": reconciled_running_rounds,
            }
            write_auto_advance_result(iteration_dir, result)
            return result
    else:
        round_item = ready_rounds[0]
        round_id = _round_id(round_item)

    if (ready_rounds or target_round_id) and not dependencies_satisfied(round_item, data=queue):
        result = {
            "status": "blocked",
            "mode": mode,
            "dry_run": dry_run,
            "reason": "target_dependencies_not_satisfied" if target_round_id else "dependencies_not_satisfied",
            "round_id": round_id,
            "queue_path": str(queue_path),
        }
        write_auto_advance_result(iteration_dir, result)
        return result

    if str(round_item.get("status", "")).lower() != "running":
        mark_round_status(round_id, "running", path=queue_path)
    queue = load_queue(queue_path)
    running_round = next((item for item in queue.get("rounds", []) if _round_id(item) == round_id), round_item)

    current_round = build_current_round(running_round)
    next_allowed_action = build_next_allowed_action(running_round)
    codex_task_brief = build_codex_task_brief(running_round)
    task_id = _extract_execution_task_id(running_round)
    result_path = results_root / round_id / "RESULT.json"
    codex_result = _read_json(result_path)

    _write_json(iteration_dir / "CURRENT_ROUND.json", current_round)
    _write_text(iteration_dir / "NEXT_ALLOWED_ACTION.md", next_allowed_action)
    _write_text(iteration_dir / "CODEX_TASK_BRIEF.md", codex_task_brief)
    execution_request = write_execution_request(running_round, iteration_dir=iteration_dir, dry_run=dry_run)

    if mode not in {"prepare_only", "execute"}:
        raise ValueError(f"Unknown runner mode: {mode}")

    execution_result = {
        "status": "prepare_only",
        "reason": "runner mode is prepare_only",
        "request": execution_request,
    }
    collect_result_data: dict[str, Any] = {}
    execution_mode = _round_execution_mode(running_round)
    if execution_mode == "codex":
        package_result = build_codex_task_package_for_round(running_round)
        execution_result = {
            "status": "prepare_only",
            "reason": "runner mode is prepare_only",
            "execution_mode": "codex",
            "request": execution_request,
            "package_result": package_result,
        }

    if mode == "execute":
        if execution_mode == "local_safe" and dry_run:
            execution_result = {
                "status": "dry_run",
                "returncode": 0,
                "execution_mode": "local_safe",
                "command": build_local_safe_command(
                    running_round,
                    execution_root=execution_root,
                    observer_dir=observer_dir,
                ),
                "stdout": "",
                "stderr": "",
            }
        elif execution_mode == "local_action" and dry_run:
            execution_result = {
                "status": "dry_run",
                "returncode": 0,
                "execution_mode": "local_action",
                "command": build_local_action_command(
                    running_round,
                    execution_root=execution_root,
                    observer_dir=observer_dir,
                ),
                "stdout": "",
                "stderr": "",
            }
        elif execution_mode == "codex":
            execution_result = run_codex_execution(running_round, dry_run=dry_run)
        elif execution_mode == "local_safe":
            execution_result = run_local_safe_execution(
                running_round,
                iteration_dir=iteration_dir,
                execution_root=execution_root,
                observer_dir=observer_dir,
            )
        elif execution_mode == "failure_injection":
            execution_result = run_failure_injection_execution(
                running_round,
                execution_root=execution_root,
                observer_dir=observer_dir,
            )
        elif execution_mode == "local_action":
            execution_result = run_local_action_execution(
                running_round,
                execution_root=execution_root,
                observer_dir=observer_dir,
            )
        else:
            execution_result = run_execution_engine(running_round, iteration_dir=iteration_dir, engine=engine, dry_run=dry_run)
        _write_json(iteration_dir / "EXECUTION_ENGINE_RESULT.json", execution_result)
        if execution_result.get("status") in {"execution_unavailable", "execution_failed", "codex_execution_failed", "blocked"}:
            _write_text(
                iteration_dir / "NEXT_ALLOWED_ACTION.md",
                build_human_decision_action(round_id, "Execution engine was unavailable or failed."),
            )
        collect_result_data = collect_result(
            round_id=round_id,
            task_id=task_id,
            execution_root=execution_root,
            results_root=results_root,
        )
        if execution_mode == "codex":
            collect_result_data = maybe_intake_codex_result(
                running_round,
                results_root=results_root,
            )
            maybe_generate_codex_verification(
                running_round,
                results_root=results_root,
                verification_dir=verification_dir,
                observer_path=observer_dir / "LATEST_FILE_CHANGES.json",
            )
        if not dry_run and execution_result.get("returncode") == 0:
            maybe_generate_local_verification(
                running_round,
                results_root=results_root,
                verification_dir=verification_dir,
            )
        codex_result = collect_result_data

    execution_status = collect_execution_status(round_id, task_id, results_root=results_root)
    gate_decision: dict[str, Any] = {}
    queue_final_status = ""
    round_summary_result: dict[str, Any] = {}
    project_control_result: dict[str, Any] = {}

    if mode == "execute" and gate_after_execute:
        gate_decision = evaluate_gate(
            round_id=round_id,
            iteration_dir=iteration_dir,
            results_root=results_root,
            verification_dir=verification_dir,
            observer_dir=observer_dir,
        )
        gate_decision = apply_api_judgment_after_gate(
            round_id=round_id,
            gate_decision=gate_decision,
            iteration_dir=iteration_dir,
            api_context_dir=api_context_dir,
        )
        queue_final_status = apply_gate_decision_to_queue(round_id, gate_decision, queue_path=queue_path)
        write_current_round_final_status(iteration_dir, round_id, queue_final_status)
        round_summary_result = generate_round_summary(
            round_id=round_id,
            results_root=results_root,
            verification_dir=verification_dir,
        )
        project_control_result = refresh_project_control_state(
            queue_path=queue_path,
            results_root=results_root,
            project_state_dir=iteration_dir.parent / "project_state",
        )

    auto_goal_result: dict[str, Any] = {}
    if auto_goal and gate_decision.get("next_allowed_action") == "start_next_ready_round":
        auto_goal_result = run_auto_goal_chain(
            queue_path=queue_path,
            goal_state_dir=iteration_dir.parent / "goal_state",
            project_state_dir=iteration_dir.parent / "project_state",
            queue_root=queue_path.parent,
            results_root=results_root,
        )
        if auto_goal_result.get("passed"):
            project_control_result = refresh_project_control_state(
                queue_path=queue_path,
                results_root=results_root,
                project_state_dir=iteration_dir.parent / "project_state",
            )

    result = {
        "status": "started",
        "mode": mode,
        "dry_run": dry_run,
        "auto_goal": auto_goal,
        "round_id": round_id,
        "task_id": task_id,
        "queue_path": str(queue_path),
        "current_round_path": str(iteration_dir / "CURRENT_ROUND.json"),
        "next_allowed_action_path": str(iteration_dir / "NEXT_ALLOWED_ACTION.md"),
        "codex_task_brief_path": str(iteration_dir / "CODEX_TASK_BRIEF.md"),
        "execution_request_path": str(iteration_dir / "EXECUTION_REQUEST.json"),
        "execution_result": execution_result,
        "execution_status": execution_status,
        "collected_result": collect_result_data,
        "gate_decision": gate_decision,
        "verification_found": bool(gate_decision.get("checks", {}).get("verification_exists")),
        "verification_passed": bool(gate_decision.get("checks", {}).get("verification_passed")),
        "queue_final_status": queue_final_status,
        "round_summary_result": round_summary_result,
        "project_control_result": project_control_result,
        "auto_goal_result": auto_goal_result,
        "result_path": str(result_path),
        "result_exists": result_path.exists(),
        "codex_result": codex_result,
    }
    write_auto_advance_result(iteration_dir, result)
    return result


def run_auto_advance(
    max_rounds: int,
    queue_path: str | Path = DEFAULT_QUEUE_PATH,
    iteration_dir: str | Path = DEFAULT_ITERATION_DIR,
    results_root: str | Path = ROOT / "runtime" / "results",
    execution_root: str | Path = ROOT / "runtime" / "execution_engine",
    verification_dir: str | Path = ROOT / "runtime" / "verification",
    observer_dir: str | Path = ROOT / "runtime" / "observer",
    api_context_dir: str | Path = DEFAULT_API_CONTEXT_DIR,
    mode: str = "prepare_only",
    engine: str | None = None,
    dry_run: bool = False,
    auto_goal: bool = False,
    target_round_id: str = "",
) -> dict[str, Any]:
    queue_path = _resolve_path(queue_path)
    iteration_dir = _resolve_path(iteration_dir)
    results_root = _resolve_path(results_root)
    execution_root = _resolve_path(execution_root)
    verification_dir = _resolve_path(verification_dir)
    observer_dir = _resolve_path(observer_dir)
    api_context_dir = _resolve_path(api_context_dir)

    rounds_run = 0
    history: list[dict[str, Any]] = []
    stop_reason = "max_rounds_reached"

    while rounds_run < max_rounds:
        start_result = run_once(
            queue_path=queue_path,
            iteration_dir=iteration_dir,
            results_root=results_root,
            execution_root=execution_root,
            verification_dir=verification_dir,
            observer_dir=observer_dir,
            api_context_dir=api_context_dir,
            mode=mode,
            engine=engine,
            gate_after_execute=False,
            dry_run=dry_run,
            auto_goal=False,
            target_round_id=target_round_id if rounds_run == 0 else "",
        )
        history.append({"phase": "start", **start_result})

        if start_result.get("status") != "started":
            stop_reason = str(start_result.get("reason") or start_result.get("status") or "not_started")
            break

        round_id = str(start_result["round_id"])
        decision = evaluate_gate(
            round_id=round_id,
            iteration_dir=iteration_dir,
            results_root=results_root,
            verification_dir=verification_dir,
            observer_dir=observer_dir,
        )
        history.append({"phase": "gate", **decision})

        action = decision.get("next_allowed_action")
        final_status = apply_gate_decision_to_queue(round_id, decision, queue_path=queue_path)
        write_current_round_final_status(iteration_dir, round_id, final_status)
        history.append({"phase": "queue_update", "round_id": round_id, "status": final_status})
        summary_result = generate_round_summary(
            round_id=round_id,
            results_root=results_root,
            verification_dir=verification_dir,
        )
        history.append({"phase": "round_summary", "round_id": round_id, **summary_result})
        project_control_result = refresh_project_control_state(
            queue_path=queue_path,
            results_root=results_root,
            project_state_dir=iteration_dir.parent / "project_state",
        )
        history.append({"phase": "project_control", "round_id": round_id, **project_control_result})

        if action != "start_next_ready_round":
            if auto_goal and action == "stop_due_to_failure":
                recovery_result = run_recovery_chain(
                    failed_round_id=round_id,
                    queue_path=queue_path,
                    iteration_dir=iteration_dir,
                    queue_root=queue_path.parent,
                    results_root=results_root,
                    verification_dir=verification_dir,
                    project_state_dir=iteration_dir.parent / "project_state",
                )
                history.append({"phase": "recovery", "round_id": round_id, **recovery_result})
                if recovery_result.get("passed"):
                    continue
                stop_reason = str(recovery_result.get("status") or action or "gate_blocked")
                break
            stop_reason = str(action or "gate_blocked")
            break

        if auto_goal:
            auto_goal_result = run_auto_goal_chain(
                queue_path=queue_path,
                goal_state_dir=iteration_dir.parent / "goal_state",
                project_state_dir=iteration_dir.parent / "project_state",
                queue_root=queue_path.parent,
                results_root=results_root,
            )
            history.append({"phase": "auto_goal", "round_id": round_id, **auto_goal_result})
            if not auto_goal_result.get("passed"):
                stop_reason = str(auto_goal_result.get("status") or "auto_goal_failed")
                break
            refreshed_after_goal = refresh_project_control_state(
                queue_path=queue_path,
                results_root=results_root,
                project_state_dir=iteration_dir.parent / "project_state",
            )
            history.append({"phase": "project_control_after_goal", "round_id": round_id, **refreshed_after_goal})

        rounds_run += 1

    result = {
        "status": "completed" if rounds_run == max_rounds else "stopped",
        "mode": mode,
        "dry_run": dry_run,
        "auto_goal": auto_goal,
        "rounds_run": rounds_run,
        "max_rounds": max_rounds,
        "stop_reason": stop_reason,
        "history": history,
    }
    write_auto_advance_result(iteration_dir, result)
    return result


def run_auto_loop(
    max_rounds: int = DEFAULT_AUTO_LOOP_MAX_ROUNDS,
    queue_path: str | Path = DEFAULT_QUEUE_PATH,
    iteration_dir: str | Path = DEFAULT_ITERATION_DIR,
    results_root: str | Path = ROOT / "runtime" / "results",
    execution_root: str | Path = ROOT / "runtime" / "execution_engine",
    verification_dir: str | Path = ROOT / "runtime" / "verification",
    observer_dir: str | Path = ROOT / "runtime" / "observer",
    api_context_dir: str | Path = DEFAULT_API_CONTEXT_DIR,
    mode: str = "execute",
    engine: str | None = None,
    dry_run: bool = False,
    target_round_id: str = "",
) -> dict[str, Any]:
    if max_rounds <= 0:
        max_rounds = DEFAULT_AUTO_LOOP_MAX_ROUNDS
    return run_auto_advance(
        max_rounds=max_rounds,
        queue_path=queue_path,
        iteration_dir=iteration_dir,
        results_root=results_root,
        execution_root=execution_root,
        verification_dir=verification_dir,
        observer_dir=observer_dir,
        api_context_dir=api_context_dir,
        mode=mode,
        engine=engine,
        dry_run=dry_run,
        auto_goal=True,
        target_round_id=target_round_id,
    )


def apply_gate_decision_to_queue(
    round_id: str,
    decision: dict[str, Any],
    queue_path: str | Path = DEFAULT_QUEUE_PATH,
) -> str:
    action = decision.get("next_allowed_action")
    if action == "start_next_ready_round":
        mark_round_status(round_id, "accepted", path=queue_path)
        return "accepted"
    if action == "request_human_decision":
        mark_round_status(round_id, "blocked", path=queue_path)
        return "blocked"
    if action in {"stop_due_to_failure", "stop_due_to_drift", "stop_due_to_scope_drift"}:
        mark_round_status(round_id, "failed", path=queue_path)
        return "failed"
    mark_round_status(round_id, "blocked", path=queue_path)
    return "blocked"


def write_current_round_final_status(iteration_dir: str | Path, round_id: str, status: str) -> None:
    current_path = _resolve_path(iteration_dir) / "CURRENT_ROUND.json"
    current = _read_json(current_path)
    if str(current.get("round_id") or current.get("id") or "") != round_id:
        return
    current["status"] = status
    current["updated_at"] = _now()
    _write_json(current_path, current)


def reconcile_completed_running_rounds(
    queue_path: str | Path = DEFAULT_QUEUE_PATH,
    iteration_dir: str | Path = DEFAULT_ITERATION_DIR,
    results_root: str | Path = ROOT / "runtime" / "results",
) -> list[dict[str, Any]]:
    queue_path = _resolve_path(queue_path)
    iteration_dir = _resolve_path(iteration_dir)
    results_root = _resolve_path(results_root)
    queue = load_queue(queue_path)
    updates: list[dict[str, Any]] = []
    for item in queue.get("rounds", []):
        if str(item.get("status", "")).lower() != "running":
            continue
        round_id = _round_id(item)
        if not round_id:
            continue
        gate_path = results_root / round_id / "GATE_DECISION.json"
        if not gate_path.exists():
            continue
        decision = _read_json(gate_path)
        action = decision.get("next_allowed_action")
        if action not in {
            "start_next_ready_round",
            "request_human_decision",
            "stop_due_to_failure",
            "stop_due_to_drift",
            "stop_due_to_scope_drift",
        }:
            continue
        final_status = apply_gate_decision_to_queue(round_id, decision, queue_path=queue_path)
        write_current_round_final_status(iteration_dir, round_id, final_status)
        updates.append(
            {
                "round_id": round_id,
                "status": final_status,
                "reason": "round-scoped gate decision already exists",
                "gate_path": str(gate_path),
            }
        )
    return updates


def main() -> None:
    parser = argparse.ArgumentParser(description="Run one Workbench round queue iteration.")
    parser.add_argument("--once", action="store_true", help="Run one ready round.")
    parser.add_argument("--max-rounds", type=int, default=0, help="Run up to N accepted rounds.")
    parser.add_argument("--auto-loop", action="store_true", help="Run a bounded self-iteration loop with auto-goal enabled.")
    parser.add_argument("--queue-path", default=str(DEFAULT_QUEUE_PATH))
    parser.add_argument("--iteration-dir", default=str(DEFAULT_ITERATION_DIR))
    parser.add_argument("--results-root", default=str(ROOT / "runtime" / "results"))
    parser.add_argument("--execution-root", default=str(ROOT / "runtime" / "execution_engine"))
    parser.add_argument("--verification-dir", default=str(ROOT / "runtime" / "verification"))
    parser.add_argument("--observer-dir", default=str(ROOT / "runtime" / "observer"))
    parser.add_argument("--mode", choices=["prepare_only", "execute"], default="prepare_only")
    parser.add_argument("--execute-engine", action="store_true", help="Deprecated alias for --mode execute.")
    parser.add_argument("--engine", default=None, help="Optional execution engine name.")
    parser.add_argument("--dry-run", action="store_true", help="Build execution request without calling execution_engine_switch.py.")
    parser.add_argument("--auto-goal", action="store_true", help="Generate and register the next round after a passing gate.")
    parser.add_argument("--control", choices=["pause", "stop", "clear"], default="", help="Update runner control state without modifying queue status.")
    parser.add_argument("--clear-control", action="store_true", help="Clear pause/stop control state before running.")
    parser.add_argument("--api-judgment-only", action="store_true", help="Build API context and judgment prompt without executing or mutating queue.")
    parser.add_argument("--api-context-dir", default=str(DEFAULT_API_CONTEXT_DIR))
    parser.add_argument("--round-id", default="", help="Optional round id for read-only API judgment context.")
    args = parser.parse_args()
    mode = "execute" if args.execute_engine else args.mode

    if args.control:
        result = clear_runner_control(args.iteration_dir) if args.control == "clear" else write_runner_control(args.control, args.iteration_dir)
        print("AUTO_ADVANCE_RESULT")
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    if args.clear_control:
        clear_runner_control(args.iteration_dir)

    if args.api_judgment_only:
        result = run_api_judgment_only(
            round_id=args.round_id or None,
            queue_path=args.queue_path,
            iteration_dir=args.iteration_dir,
            results_root=args.results_root,
            verification_dir=args.verification_dir,
            api_context_dir=args.api_context_dir,
        )
        print("AUTO_ADVANCE_RESULT")
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    if not args.once and args.max_rounds <= 0 and not args.auto_loop:
        parser.print_help()
        return

    if args.auto_loop:
        result = run_auto_loop(
            max_rounds=args.max_rounds or DEFAULT_AUTO_LOOP_MAX_ROUNDS,
            queue_path=args.queue_path,
            iteration_dir=args.iteration_dir,
            results_root=args.results_root,
            execution_root=args.execution_root,
            verification_dir=args.verification_dir,
            observer_dir=args.observer_dir,
            api_context_dir=args.api_context_dir,
            mode=mode,
            engine=args.engine,
            dry_run=args.dry_run,
            target_round_id=args.round_id,
        )
    elif args.max_rounds > 0:
        result = run_auto_advance(
            max_rounds=args.max_rounds,
            queue_path=args.queue_path,
            iteration_dir=args.iteration_dir,
            results_root=args.results_root,
            execution_root=args.execution_root,
            verification_dir=args.verification_dir,
            observer_dir=args.observer_dir,
            api_context_dir=args.api_context_dir,
            mode=mode,
            engine=args.engine,
            dry_run=args.dry_run,
            auto_goal=args.auto_goal,
            target_round_id=args.round_id,
        )
    else:
        result = run_once(
            queue_path=args.queue_path,
            iteration_dir=args.iteration_dir,
            results_root=args.results_root,
            execution_root=args.execution_root,
            verification_dir=args.verification_dir,
            observer_dir=args.observer_dir,
            mode=mode,
            engine=args.engine,
            dry_run=args.dry_run,
            auto_goal=args.auto_goal,
            target_round_id=args.round_id,
        )

    print("AUTO_ADVANCE_RESULT")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
