
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from scripts.phase_goal_service import (
    get_phase,
    list_phase_tasks,
    update_phase_status,
    update_phase_task_status,
    add_phase_execution_log,
    add_phase_review,
)
from scripts.ai_fix_loop_service import auto_fix_loop
from scripts.runtime_state_service import (
    ensure_runtime_tables,
    set_runtime_state,
    append_runtime_log,
    should_stop,
    clear_stop_request,
)
from scripts.flow_test_service import run_flow_test

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "runtime" / "dev_console.db"


def _conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


from scripts.flow_test_service import run_flow_test

def _maybe_run_flow_validation(conn, task: dict, project_root: str) -> dict | None:
    flow_code = str(task.get("flow_code") or "").strip()
    if not flow_code:
        return None

    context = {
        "company_abbr": task.get("company_abbr") or "TESTA",
        "carrier_id": task.get("carrier_id") or 1,
        "carrier_name": task.get("carrier_name") or "测试车公司",
        "driver_ref": task.get("driver_ref") or "DRIVER001",
        "vehicle_ref": task.get("vehicle_ref") or "VEH001",
        "operator_user": task.get("operator_user") or "workbench",
        "service_date": task.get("service_date") or "2026-04-15",
        "start_time": task.get("start_time") or "10:00",
    }
    return run_flow_test(conn, flow_code=flow_code, context=context, project_root=project_root)


def _get_task(task_code: str) -> dict | None:
    conn = _conn()
    try:
        cur = conn.cursor()
        cur.execute("""
        SELECT task_code, title, description, priority, status,
               related_files, related_tables, tests_to_run, done_definition
        FROM dev_tasks
        WHERE task_code = ?
        """, (task_code,))
        row = cur.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def _parse_first_related_file(task: dict) -> str:
    raw = task.get("related_files") or ""
    if not raw:
        return ""
    raw = raw.strip()
    if raw.startswith("[") and raw.endswith("]"):
        try:
            arr = json.loads(raw)
            if isinstance(arr, list) and arr:
                return str(arr[0]).strip()
        except Exception:
            pass
    for sep in ["\n", ",", ";"]:
        if sep in raw:
            for part in raw.split(sep):
                part = part.strip()
                if part:
                    return part
    return raw


def _parse_first_test_command(task: dict) -> str:
    raw = task.get("tests_to_run") or ""
    if not raw:
        return ""
    for line in raw.splitlines():
        line = line.strip()
        if line:
            return line
    return raw.strip()


def get_next_runnable_task(phase_code: str) -> dict | None:
    tasks = list_phase_tasks(phase_code)
    for task in tasks:
        if task["status"] in ("done", "skipped"):
            continue
        return task
    return None


def execute_task_unit(phase_code: str, task_code: str, project_root: str, max_rounds: int = 2) -> dict:
    task = _get_task(task_code)
    if not task:
        update_phase_task_status(phase_code, task_code, "blocked")
        add_phase_execution_log(
            phase_code=phase_code,
            task_code=task_code,
            action_type="task_lookup_failed",
            result_summary="未找到 dev_tasks 中的任务定义。",
            is_success=False,
        )
        return {
            "ok": False,
            "task_code": task_code,
            "reason": "task_not_found",
        }

    target_file = _parse_first_related_file(task)
    custom_command = _parse_first_test_command(task)

    if not target_file:
        update_phase_task_status(phase_code, task_code, "blocked")
        add_phase_execution_log(
            phase_code=phase_code,
            task_code=task_code,
            action_type="task_missing_target_file",
            result_summary="未找到 related_files，无法自动执行。",
            payload_json=task,
            is_success=False,
        )
        return {
            "ok": False,
            "task_code": task_code,
            "reason": "missing_related_file",
            "task": task,
        }

    result = auto_fix_loop(
        project_root=project_root,
        target_file=target_file,
        task_title=f"{task_code} {task.get('title', '')}",
        custom_command=custom_command,
        max_rounds=max_rounds,
    )

    if result.get("ok"):
        # 这里只记录“代码修复通过”，不立即标记 done
        # done 必须等 run_phase_executor_once 里的 flow validation 也通过之后再写
        add_phase_execution_log(
            phase_code=phase_code,
            task_code=task_code,
            action_type="task_auto_fixed_and_passed",
            result_summary="自动修复通过，等待通路验证。",
            payload_json=result,
            is_success=True,
        )
        return {
            "ok": True,
            "task_code": task_code,
            "target_file": target_file,
            "fix_loop": result,
            "task": task,
        }

    update_phase_task_status(phase_code, task_code, "failed")
    add_phase_execution_log(
        phase_code=phase_code,
        task_code=task_code,
        action_type="task_auto_fix_failed",
        result_summary="自动修复循环未成功。",
        payload_json=result,
        is_success=False,
    )
    return {
        "ok": False,
        "task_code": task_code,
        "reason": "auto_fix_failed",
        "target_file": target_file,
        "fix_loop": result,
        "task": task,
    }


def run_phase_executor_once(phase_code: str, project_root: str) -> dict:
    ensure_runtime_tables()
    clear_stop_request()

    phase = get_phase(phase_code)
    if not phase:
        raise ValueError(f"未找到阶段：{phase_code}")

    next_task = get_next_runnable_task(phase_code)
    if not next_task:
        set_runtime_state(
            run_status="waiting_review",
            phase_code=phase_code,
            progress_pct=100,
            current_action="阶段待验收",
            message="当前阶段没有可执行子任务。",
        )
        update_phase_status(phase_code, "waiting_review", "")
        return {
            "phase_code": phase_code,
            "status": "waiting_review",
            "message": "当前阶段没有可执行子任务。",
        }

    task_code = next_task["task_code"]
    task = _get_task(task_code)
    target_file = _parse_first_related_file(task) if task else ""

    set_runtime_state(
        run_status="running",
        phase_code=phase_code,
        task_code=task_code,
        target_file=target_file,
        current_round=0,
        current_action="准备执行任务",
        progress_pct=5,
        message=f"开始执行 {task_code}",
    )
    append_runtime_log(
        message=f"开始执行任务 {task_code}",
        phase_code=phase_code,
        task_code=task_code,
        action_type="task_start",
    )
    update_phase_status(phase_code, "running", task_code)
    update_phase_task_status(phase_code, task_code, "running")
    set_runtime_state(
        run_status="running",
        phase_code=phase_code,
        task_code=task_code,
        target_file=target_file,
        current_round=1,
        current_action="自动修复循环中",
        progress_pct=30,
        message=f"正在修复 {target_file}",
    )
    append_runtime_log(
        message=f"进入自动修复循环：{target_file}",
        phase_code=phase_code,
        task_code=task_code,
        action_type="fix_loop_start",
        payload={"target_file": target_file},
    )

    result = execute_task_unit(
        phase_code=phase_code,
        task_code=task_code,
        project_root=project_root,
        max_rounds=int(phase.get("max_rounds") or 2),
    )

    if result.get("ok"):
        append_runtime_log(
            message=f"代码修复完成，开始通路验证：{task_code}",
            phase_code=phase_code,
            task_code=task_code,
            action_type="flow_validation_start",
            payload={"task_code": task_code},
        )
        set_runtime_state(
            run_status="running",
            phase_code=phase_code,
            task_code=task_code,
            target_file=target_file,
            current_round=1,
            current_action="通路验证中",
            progress_pct=75,
            message=f"正在验证业务通路：{task_code}",
        )

        flow_result = _maybe_run_flow_validation(_conn(), next_task, project_root)

        if flow_result and not flow_result.get("success"):
            update_phase_task_status(phase_code, task_code, "blocked")
            add_phase_execution_log(
                phase_code=phase_code,
                task_code=task_code,
                action_type="task_flow_validation_failed",
                result_summary=flow_result.get("summary", "通路验证失败"),
                payload_json=flow_result,
                is_success=False,
            )
            append_runtime_log(
                message=f"通路验证失败：{flow_result.get('summary', 'unknown error')}",
                phase_code=phase_code,
                task_code=task_code,
                action_type="flow_validation_failed",
                payload=flow_result,
            )
            set_runtime_state(
                run_status="blocked",
                phase_code=phase_code,
                task_code=task_code,
                target_file=target_file,
                current_round=1,
                current_action="通路验证失败",
                progress_pct=100,
                message=flow_result.get("summary", "通路验证失败"),
            )
            result = {
                **result,
                "ok": False,
                "reason": "flow_validation_failed",
                "flow_result": flow_result,
            }

        elif flow_result and flow_result.get("success"):
            update_phase_task_status(phase_code, task_code, "done")
            add_phase_execution_log(
                phase_code=phase_code,
                task_code=task_code,
                action_type="task_flow_validation_passed",
                result_summary=flow_result.get("summary", "通路验证通过"),
                payload_json=flow_result,
                is_success=True,
            )

            append_runtime_log(
                message=f"通路验证通过：{flow_result.get('summary', '')}",
                phase_code=phase_code,
                task_code=task_code,
                action_type="flow_validation_passed",
                payload=flow_result,
            )
            set_runtime_state(
                run_status="running",
                phase_code=phase_code,
                task_code=task_code,
                target_file=target_file,
                current_round=1,
                current_action="任务完成",
                progress_pct=100,
                message=f"{task_code} 已完成，通路验证通过",
            )
            result = {
                **result,
                "flow_result": flow_result,
            }

    return {
        "phase_code": phase_code,
        "current_task_code": task_code,
        "result": result,
    }


def run_phase_until_blocked(phase_code: str, project_root: str, max_tasks: int = 3) -> dict:
    ensure_runtime_tables()
    clear_stop_request()

    history = []
    for _ in range(max_tasks):
        if should_stop():
            set_runtime_state(
                run_status="stopped",
                phase_code=phase_code,
                current_action="安全停止",
                message="收到停止请求，已在任务边界安全停止。",
                progress_pct=100,
            )
            append_runtime_log(
                message="收到停止请求，阶段执行已安全停止。",
                phase_code=phase_code,
                action_type="stop_requested",
            )
            return {
                "phase_code": phase_code,
                "status": "stopped",
                "history": history,
            }

        step = run_phase_executor_once(phase_code, project_root)
        history.append(step)

        result = step.get("result", {})
        if not result or not result.get("ok"):
            return {
                "phase_code": phase_code,
                "status": "blocked_or_needs_review",
                "history": history,
            }

    return {
        "phase_code": phase_code,
        "status": "max_tasks_reached",
        "history": history,
    }