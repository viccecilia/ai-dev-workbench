from __future__ import annotations

import argparse
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in __import__("sys").path:
    __import__("sys").path.insert(0, str(ROOT))

from scripts.local_action_registry import validate_action_package


DEFAULT_PARSED_GOAL_PATH = ROOT / "runtime" / "goal_state" / "PARSED_GOAL.json"
DEFAULT_QUEUE_ROOT = ROOT / "workbench_execution_queue"
DEFAULT_REPORT_PATH = ROOT / "runtime" / "goal_state" / "ROUND_AUTO_GENERATION_RESULT.json"
DEFAULT_STRATEGY_PATH = ROOT / "runtime" / "project_state" / "ROUND_STRATEGY.json"
DEFAULT_STRATEGY_ACTION_MAP_PATH = ROOT / "runtime" / "project_state" / "strategy_action_map.json"
DEFAULT_RESULTS_ROOT = ROOT / "runtime" / "results"
DANGEROUS_ACTIONS = {"shell_command", "arbitrary_python", "delete_file", "network_request", "database_write"}


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def resolve_workspace_path(path: str | Path) -> Path:
    value = Path(path)
    return value if value.is_absolute() else ROOT / value


def read_json(path: str | Path) -> dict[str, Any]:
    target = resolve_workspace_path(path)
    if not target.exists():
        return {}
    data = json.loads(target.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {"value": data}


def write_text(path: str | Path, text: str) -> None:
    target = resolve_workspace_path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


def write_json(path: str | Path, data: dict[str, Any]) -> None:
    target = resolve_workspace_path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def display_path(path: str | Path) -> str:
    target = resolve_workspace_path(path)
    try:
        return str(target.relative_to(ROOT))
    except ValueError:
        return str(target)


def suffix_from_goal_id(goal_id: str) -> str:
    match = re.search(r"(\d+)$", goal_id)
    if not match:
        return "001"
    return match.group(1)


def derive_round_id(goal_id: str) -> str:
    return f"ROUND-AUTO-{suffix_from_goal_id(goal_id)}"


def derive_task_id(goal_id: str) -> str:
    return f"TASK-AUTO-{suffix_from_goal_id(goal_id)}-LOCAL-ACTION"


def is_ui_input_goal(goal: dict[str, Any]) -> bool:
    reason = str(goal.get("reason") or "").strip().lower()
    action_hint = str(goal.get("action_hint") or "").strip().lower()
    source = str(goal.get("source") or "").strip().lower()
    return source == "ui_input" or reason == "ui_input" or "control_room_task_input" in action_hint


def derive_codex_round_id(goal_id: str) -> str:
    return f"ROUND-CODEX-{suffix_from_goal_id(goal_id)}"


def derive_codex_task_id(goal_id: str) -> str:
    return f"TASK-CODEX-{suffix_from_goal_id(goal_id)}"


def derive_action_id(goal_id: str) -> str:
    return f"ACTION-AUTO-{suffix_from_goal_id(goal_id)}-001"


def load_strategy(strategy_path: str | Path | None) -> dict[str, Any]:
    if strategy_path is None:
        return {"strategy": "expansion", "next_round_type": "EXPANSION_ROUND"}
    strategy = read_json(strategy_path)
    return strategy or {"strategy": "expansion", "next_round_type": "EXPANSION_ROUND"}


def load_strategy_action_map(strategy_action_map_path: str | Path) -> dict[str, Any]:
    return read_json(strategy_action_map_path) or {"strategies": {}}


def normalize_strategy_name(strategy_state: dict[str, Any]) -> str:
    return str(strategy_state.get("strategy") or "expansion").strip().lower() or "expansion"


def get_strategy_policy(strategy_name: str, strategy_action_map: dict[str, Any]) -> dict[str, Any]:
    policies = strategy_action_map.get("strategies") or {}
    policy = policies.get(strategy_name)
    if isinstance(policy, dict):
        return policy
    if strategy_name in {"expansion", "expansion_safe", "safe_expansion"}:
        return {"allowed_actions": ["write_file"], "path_policy": "new_path_only"}
    return {}


def latest_changed_file(strategy_state: dict[str, Any], results_root: str | Path = DEFAULT_RESULTS_ROOT) -> str:
    latest_round_id = str(strategy_state.get("latest_round_id") or "")
    if not latest_round_id:
        return ""
    result = read_json(resolve_workspace_path(results_root) / latest_round_id / "RESULT.json")
    for item in result.get("files_changed") or []:
        candidate = str(item).replace("\\", "/")
        if candidate.startswith("runtime/test_creation/"):
            return candidate
    return ""


def choose_existing_target(
    goal: dict[str, Any],
    strategy_state: dict[str, Any],
    results_root: str | Path = DEFAULT_RESULTS_ROOT,
) -> str:
    expected_output = goal.get("expected_output") or []
    for item in expected_output:
        candidate = str(item).replace("\\", "/")
        if resolve_workspace_path(candidate).exists():
            return candidate

    latest = latest_changed_file(strategy_state, results_root=results_root)
    if latest and resolve_workspace_path(latest).exists():
        return latest

    if expected_output:
        return str(expected_output[0]).replace("\\", "/")
    return ""


def validate_goal(
    goal: dict[str, Any],
    strategy_name: str = "expansion",
    strategy_policy: dict[str, Any] | None = None,
) -> list[str]:
    errors: list[str] = []
    if not goal.get("passed", True):
        errors.extend(str(item) for item in goal.get("errors", []))
    if goal.get("goal_type") != "local_action":
        errors.append(f"unsupported goal_type: {goal.get('goal_type')}")

    allowed_actions = goal.get("allowed_actions") or []
    if not isinstance(allowed_actions, list):
        errors.append("allowed_actions must be a list")
        allowed_actions = []
    dangerous = sorted(set(str(item) for item in allowed_actions) & DANGEROUS_ACTIONS)
    if dangerous:
        errors.append(f"dangerous allowed action is not supported: {', '.join(dangerous)}")
    strategy_policy = strategy_policy or {"allowed_actions": ["write_file"]}
    executable_actions = [
        str(item)
        for item in strategy_policy.get("allowed_actions", ["write_file"])
        if str(item) != "verify_only"
    ]
    if not executable_actions:
        errors.append(f"strategy has no executable local action: {strategy_name}")

    expected_output = goal.get("expected_output") or []
    if not isinstance(expected_output, list) or len(expected_output) != 1:
        errors.append("first version requires exactly one expected_output file")

    target_scope = str(goal.get("target_scope") or "")
    if expected_output and target_scope and not str(expected_output[0]).replace("\\", "/").startswith(target_scope.replace("\\", "/")):
        errors.append("expected_output must stay within target_scope")

    return errors


def build_strategy_action(
    goal: dict[str, Any],
    strategy_name: str,
    strategy_policy: dict[str, Any],
    strategy_state: dict[str, Any],
    results_root: str | Path = DEFAULT_RESULTS_ROOT,
) -> dict[str, Any]:
    goal_id = str(goal["goal_id"])
    action_id = derive_action_id(goal_id)
    expected_action_type = str(goal.get("expected_action_type") or "")
    reason = str(goal.get("reason") or "")
    if reason in {"decision_retry_with_fix", "previous_round_failed", "previous_round_blocked"} and expected_action_type:
        target_path = str((goal.get("expected_output") or [""])[0]).replace("\\", "/")
        if expected_action_type == "write_file":
            return {
                "action_id": action_id,
                "action_type": "write_file",
                "target_path": target_path,
                "content": f"{goal_id} rebuilt missing output by Workbench recovery loop.",
            }
        if expected_action_type == "append_file":
            return {
                "action_id": action_id,
                "action_type": "append_file",
                "target_path": target_path,
                "content": f"\n{goal_id} repair applied by Workbench recovery loop.",
            }
        if expected_action_type == "update_json_value":
            return {
                "action_id": action_id,
                "action_type": "update_json_value",
                "target_path": target_path,
                "json_path": "status",
                "value": "ok",
            }

    strategy_actions = [
        str(item)
        for item in strategy_policy.get("allowed_actions", ["write_file"])
        if str(item) != "verify_only"
    ]

    if strategy_name in {"expansion", "expansion_safe", "safe_expansion"} and "write_file" in strategy_actions:
        target_path = str(goal["expected_output"][0]).replace("\\", "/")
        return {
            "action_id": action_id,
            "action_type": "write_file",
            "target_path": target_path,
            "content": f"{goal_id} completed by Workbench auto round generator.",
        }

    if strategy_name == "refinement":
        target_path = choose_existing_target(goal, strategy_state, results_root=results_root)
        if "append_file" in strategy_actions:
            return {
                "action_id": action_id,
                "action_type": "append_file",
                "target_path": target_path,
                "content": f"\n{goal_id} refinement update by Workbench strategy-aware action generator.",
            }
        if "update_json_value" in strategy_actions:
            return {
                "action_id": action_id,
                "action_type": "update_json_value",
                "target_path": target_path,
                "json_path": "strategy.status",
                "value": f"{goal_id} refinement complete",
            }

    if strategy_name == "polish":
        target_path = choose_existing_target(goal, strategy_state, results_root=results_root)
        if "append_file" in strategy_actions:
            return {
                "action_id": action_id,
                "action_type": "append_file",
                "target_path": target_path,
                "content": f"\n{goal_id} polish note by Workbench strategy-aware action generator.",
            }

    raise ValueError(f"no safe action can be generated for strategy: {strategy_name}")


def build_action_package(
    goal: dict[str, Any],
    round_id: str,
    task_id: str,
    strategy_name: str = "expansion",
    strategy_policy: dict[str, Any] | None = None,
    strategy_state: dict[str, Any] | None = None,
    results_root: str | Path = DEFAULT_RESULTS_ROOT,
) -> dict[str, Any]:
    strategy_policy = strategy_policy or {"allowed_actions": ["write_file"]}
    strategy_state = strategy_state or {}
    action = build_strategy_action(
        goal,
        strategy_name=strategy_name,
        strategy_policy=strategy_policy,
        strategy_state=strategy_state,
        results_root=results_root,
    )
    return {
        "round_id": round_id,
        "task_id": task_id,
        "execution_mode": "local_action",
        "strategy": strategy_name,
        "actions": [action],
    }


def write_round_package(goal: dict[str, Any], round_dir: Path, round_id: str, task_id: str, action_package: dict[str, Any]) -> None:
    goal_id = str(goal["goal_id"])
    goal_name = str(goal["goal_name"])
    action = (action_package.get("actions") or [{}])[0]
    target_path = str(action.get("target_path") or goal["expected_output"][0]).replace("\\", "/")
    action_type = str(action.get("action_type") or "local_action")
    strategy_name = str(action_package.get("strategy") or "expansion")
    forbidden_scope = "\n".join(f"- {item}" for item in goal.get("forbidden_scope", []))
    acceptance = "\n".join(f"- {item}" for item in goal.get("acceptance_criteria", []))

    write_text(
        round_dir / "ROUND_GOAL.md",
        f"""# {round_id}

Goal ID: `{goal_id}`

Goal Name: {goal_name}

Strategy: `{strategy_name}`

Generate and execute a policy-controlled local action round from `PARSED_GOAL.json`.
""",
    )
    write_text(
        round_dir / "TASK_LIST.md",
        f"""# TASK LIST

- {task_id}
- execution_mode: local_action

## Execution Task

Run `{action_type}` from `ACTION_PACKAGE.json` through the local action registry and executor.

## Test Task

Verify that `{target_path}` exists and contains `{goal_id}`.

## Acceptance Task

Confirm result collection, independent verification, and gate decision.
""",
    )
    write_text(
        round_dir / "ALLOWED_SCOPE.md",
        f"""# Allowed Scope

Allowed target scope:

```text
{goal.get("target_scope")}
```

Expected output:

```text
{target_path}
```
""",
    )
    write_text(
        round_dir / "FORBIDDEN_SCOPE.md",
        f"""# Forbidden Scope

Do not modify:

{forbidden_scope}

Do not call external APIs, execute shell actions, run arbitrary Python, delete files, or write databases.
""",
    )
    write_text(
        round_dir / "VERIFICATION_PLAN.md",
        f"""# Verification Plan

- `ACTION_PACKAGE.json` exists.
- Registry validation passes.
- `{target_path}` reflects the generated `{action_type}` action after execution.
- Target file content contains `{goal_id}`.
- `RESULT.json` declares completion.
- `RESULT.json` includes `{target_path}` in `files_changed`.
- Gate decision passes only after independent verification.
""",
    )
    write_text(
        round_dir / "ACCEPTANCE_CRITERIA.md",
        f"""# Acceptance Criteria

{acceptance}

- Workbench Gate marks this round accepted.
""",
    )
    write_json(
        round_dir / "STATUS.json",
        {
            "round_id": round_id,
            "status": "ready",
            "task_id": task_id,
            "execution_mode": "local_action",
            "strategy": strategy_name,
            "action_package_path": display_path(round_dir / "ACTION_PACKAGE.json"),
            "generated_from_goal_id": goal_id,
            "updated_at": now(),
        },
    )
    write_json(round_dir / "ACTION_PACKAGE.json", action_package)


def build_queue_entry(round_id: str, task_id: str, round_dir: Path) -> dict[str, Any]:
    return {
        "id": round_id,
        "round_id": round_id,
        "status": "ready",
        "execution_mode": "local_action",
        "task_id": task_id,
        "path": display_path(round_dir),
        "depends_on": [],
    }


def build_codex_queue_entry(round_id: str, task_id: str, round_dir: Path) -> dict[str, Any]:
    return {
        "id": round_id,
        "round_id": round_id,
        "status": "ready",
        "execution_mode": "codex",
        "task_id": task_id,
        "path": display_path(round_dir),
        "depends_on": [],
    }


def write_codex_round_package(goal: dict[str, Any], round_dir: Path, round_id: str, task_id: str) -> None:
    goal_id = str(goal["goal_id"])
    goal_name = str(goal["goal_name"])
    forbidden_scope = "\n".join(f"- {item}" for item in goal.get("forbidden_scope", []))
    acceptance = "\n".join(f"- {item}" for item in goal.get("acceptance_criteria", []))
    task_text = str(goal.get("raw_user_task") or goal.get("original_prompt") or goal.get("action_hint") or goal_name)
    expected_output = "\n".join(str(item) for item in goal.get("expected_output", []))

    write_text(
        round_dir / "ROUND_GOAL.md",
        f"""# {round_id}

Goal ID: `{goal_id}`

Goal Name: {goal_name}

Execution Mode: `codex`

User task:

```text
{task_text}
```

Expected output requested by user/goal:

```text
{expected_output}
```
""",
    )
    write_text(
        round_dir / "TASK_LIST.md",
        f"""# TASK LIST

- {task_id}
- execution_mode: codex

## Execution Task

Use Codex to complete the user-submitted task described in `ROUND_GOAL.md`.

## Test Task

Run the smallest relevant verification for the change. If the task cannot be safely executed, write a blocked result with the reason.

## Acceptance Task

Write the required Codex output package and wait for Workbench intake, verification, and Gate.
""",
    )
    write_text(
        round_dir / "ALLOWED_SCOPE.md",
        f"""# Allowed Scope

The generated Codex round must respect the user's requested scope and the repository safety policy.

Target scope from the UI goal:

```text
{goal.get("target_scope")}
```

Expected output:

```text
{expected_output}
```
""",
    )
    write_text(
        round_dir / "FORBIDDEN_SCOPE.md",
        f"""# Forbidden Scope

Do not modify:

{forbidden_scope}

Do not write API keys, databases, `runtime/kernel/`, or unrelated business code.
""",
    )
    write_text(
        round_dir / "VERIFICATION_PLAN.md",
        """# Verification Plan

- Codex must produce `RESULT.json`, `PATCH_SUMMARY.md`, `TEST_OUTPUT.md`, `CONCLUSION.md`, `ROUND_SUMMARY.md`, and task results.
- Workbench must intake the Codex output package.
- Workbench verification must pass.
- Gate must pass before the next round can start.
""",
    )
    write_text(
        round_dir / "ACCEPTANCE_CRITERIA.md",
        f"""# Acceptance Criteria

{acceptance}

- Codex output package exists.
- Workbench Gate marks this round accepted.
""",
    )
    write_json(
        round_dir / "STATUS.json",
        {
            "round_id": round_id,
            "status": "ready",
            "task_id": task_id,
            "execution_mode": "codex",
            "generated_from_goal_id": goal_id,
            "source": "ui_input",
            "updated_at": now(),
        },
    )


def register_codex_round_in_queue(
    round_id: str,
    task_id: str,
    round_dir: str | Path,
    queue_path: str | Path,
    overwrite: bool = False,
) -> dict[str, Any]:
    queue_path = resolve_workspace_path(queue_path)
    round_dir = resolve_workspace_path(round_dir)
    queue = read_json(queue_path) if queue_path.exists() else {
        "current_round": "",
        "policy": {
            "max_rounds_per_run": 1,
            "stop_on_failure": True,
            "require_verification": True,
            "require_acceptance": True,
        },
        "rounds": [],
    }
    rounds = queue.setdefault("rounds", [])
    existing_index = next(
        (
            index
            for index, item in enumerate(rounds)
            if str(item.get("id") or item.get("round_id")) == round_id
        ),
        None,
    )
    entry = build_codex_queue_entry(round_id, task_id, round_dir)
    if existing_index is not None and not overwrite:
        return {
            "passed": False,
            "errors": [f"round_id already exists in queue: {round_id}"],
            "queue_path": str(queue_path),
            "entry": rounds[existing_index],
        }
    if existing_index is None:
        rounds.append(entry)
        action = "appended"
    else:
        rounds[existing_index] = {**rounds[existing_index], **entry}
        action = "overwritten"
    write_json(queue_path, queue)
    return {"passed": True, "errors": [], "queue_path": str(queue_path), "entry": entry, "action": action}


def register_round_in_queue(
    round_id: str,
    task_id: str,
    round_dir: str | Path,
    queue_path: str | Path,
    overwrite: bool = False,
) -> dict[str, Any]:
    queue_path = resolve_workspace_path(queue_path)
    round_dir = resolve_workspace_path(round_dir)
    queue = read_json(queue_path) if queue_path.exists() else {
        "current_round": "",
        "policy": {
            "max_rounds_per_run": 1,
            "stop_on_failure": True,
            "require_verification": True,
            "require_acceptance": True,
        },
        "rounds": [],
    }
    rounds = queue.setdefault("rounds", [])
    existing_index = next(
        (
            index
            for index, item in enumerate(rounds)
            if str(item.get("id") or item.get("round_id")) == round_id
        ),
        None,
    )
    entry = build_queue_entry(round_id, task_id, round_dir)

    if existing_index is not None and not overwrite:
        return {
            "passed": False,
            "errors": [f"round_id already exists in queue: {round_id}"],
            "queue_path": str(queue_path),
            "entry": rounds[existing_index],
        }
    if existing_index is None:
        rounds.append(entry)
        action = "appended"
    else:
        rounds[existing_index] = {**rounds[existing_index], **entry}
        action = "overwritten"

    write_json(queue_path, queue)
    return {
        "passed": True,
        "errors": [],
        "queue_path": str(queue_path),
        "entry": entry,
        "action": action,
    }


def generate_round_from_goal(
    parsed_goal_path: str | Path = DEFAULT_PARSED_GOAL_PATH,
    queue_root: str | Path = DEFAULT_QUEUE_ROOT,
    report_path: str | Path = DEFAULT_REPORT_PATH,
    queue_path: str | Path | None = None,
    strategy_path: str | Path | None = None,
    strategy_action_map_path: str | Path = DEFAULT_STRATEGY_ACTION_MAP_PATH,
    results_root: str | Path = DEFAULT_RESULTS_ROOT,
    overwrite: bool = False,
) -> dict[str, Any]:
    goal = read_json(parsed_goal_path)
    if is_ui_input_goal(goal):
        errors = []
        if not goal.get("passed", True):
            errors.extend(str(item) for item in goal.get("errors", []))
        for key in ["goal_id", "goal_name", "target_scope"]:
            if not str(goal.get(key) or "").strip():
                errors.append(f"missing required field: {key}")
        if errors:
            result = {
                "passed": False,
                "errors": errors,
                "round_id": "",
                "round_path": "",
                "execution_mode": "codex",
            }
            write_json(report_path, result)
            return result
        goal_id = str(goal["goal_id"])
        round_id = derive_codex_round_id(goal_id)
        task_id = derive_codex_task_id(goal_id)
        queue_root = resolve_workspace_path(queue_root)
        round_dir = queue_root / round_id
        write_codex_round_package(goal, round_dir, round_id, task_id)
        queue_registration = register_codex_round_in_queue(
            round_id=round_id,
            task_id=task_id,
            round_dir=round_dir,
            queue_path=queue_path or (queue_root / "queue.json"),
            overwrite=overwrite,
        )
        result = {
            "passed": bool(queue_registration.get("passed")),
            "errors": queue_registration.get("errors", []),
            "round_id": round_id,
            "task_id": task_id,
            "round_path": str(round_dir),
            "execution_mode": "codex",
            "queue_registration": queue_registration,
        }
        write_json(report_path, result)
        return result

    strategy_state = load_strategy(strategy_path)
    strategy_name = normalize_strategy_name(strategy_state)
    strategy_action_map = load_strategy_action_map(strategy_action_map_path)
    strategy_policy = get_strategy_policy(strategy_name, strategy_action_map)
    errors = validate_goal(goal, strategy_name=strategy_name, strategy_policy=strategy_policy)
    if errors:
        result = {
            "passed": False,
            "errors": errors,
            "round_id": "",
            "round_path": "",
            "strategy": strategy_name,
        }
        write_json(report_path, result)
        return result

    goal_id = str(goal["goal_id"])
    round_id = derive_round_id(goal_id)
    task_id = derive_task_id(goal_id)
    queue_root = resolve_workspace_path(queue_root)
    round_dir = queue_root / round_id
    try:
        action_package = build_action_package(
            goal,
            round_id,
            task_id,
            strategy_name=strategy_name,
            strategy_policy=strategy_policy,
            strategy_state=strategy_state,
            results_root=results_root,
        )
    except ValueError as exc:
        result = {
            "passed": False,
            "errors": [str(exc)],
            "round_id": round_id,
            "round_path": str(round_dir),
            "strategy": strategy_name,
        }
        write_json(report_path, result)
        return result
    registry_result = validate_action_package(action_package)
    if not registry_result["passed"]:
        result = {
            "passed": False,
            "errors": registry_result["errors"],
            "round_id": round_id,
            "round_path": str(round_dir),
            "strategy": strategy_name,
        }
        write_json(report_path, result)
        return result

    write_round_package(goal, round_dir, round_id, task_id, action_package)
    queue_registration = register_round_in_queue(
        round_id=round_id,
        task_id=task_id,
        round_dir=round_dir,
        queue_path=queue_path or (queue_root / "queue.json"),
        overwrite=overwrite,
    )
    if not queue_registration["passed"]:
        result = {
            "passed": False,
            "errors": queue_registration["errors"],
            "round_id": round_id,
            "task_id": task_id,
            "round_path": str(round_dir),
            "action_package_path": str(round_dir / "ACTION_PACKAGE.json"),
            "strategy": strategy_name,
            "action_type": action_package["actions"][0]["action_type"],
            "registry_validation": registry_result,
            "queue_registration": queue_registration,
        }
        write_json(report_path, result)
        return result

    result = {
        "passed": True,
        "errors": [],
        "round_id": round_id,
        "task_id": task_id,
        "round_path": str(round_dir),
        "action_package_path": str(round_dir / "ACTION_PACKAGE.json"),
        "strategy": strategy_name,
        "action_type": action_package["actions"][0]["action_type"],
        "registry_validation": registry_result,
        "queue_registration": queue_registration,
    }
    write_json(report_path, result)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a Workbench round package from PARSED_GOAL.json.")
    parser.add_argument("--parsed-goal", default=str(DEFAULT_PARSED_GOAL_PATH))
    parser.add_argument("--queue-root", default=str(DEFAULT_QUEUE_ROOT))
    parser.add_argument("--queue-path", default=None)
    parser.add_argument("--report-path", default=str(DEFAULT_REPORT_PATH))
    parser.add_argument("--strategy-path", default=str(DEFAULT_STRATEGY_PATH))
    parser.add_argument("--strategy-action-map", default=str(DEFAULT_STRATEGY_ACTION_MAP_PATH))
    parser.add_argument("--results-root", default=str(DEFAULT_RESULTS_ROOT))
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    result = generate_round_from_goal(
        parsed_goal_path=args.parsed_goal,
        queue_root=args.queue_root,
        queue_path=args.queue_path,
        report_path=args.report_path,
        strategy_path=args.strategy_path,
        strategy_action_map_path=args.strategy_action_map,
        results_root=args.results_root,
        overwrite=args.overwrite,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
