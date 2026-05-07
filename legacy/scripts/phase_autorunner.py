
from __future__ import annotations

from scripts.phase_goal_service import list_phases, add_phase_execution_log
from scripts.phase_executor import run_phase_until_blocked


def run_active_phases(project_root: str, max_tasks_per_phase: int = 3) -> dict:
    phases = list_phases()
    history = []
    for phase in phases:
        code = phase["phase_code"]
        status = phase["status"]
        if status in ("done", "archived"):
            continue

        step_result = run_phase_until_blocked(
            phase_code=code,
            project_root=project_root,
            max_tasks=max_tasks_per_phase,
        )
        history.append(step_result)

        add_phase_execution_log(
            phase_code=code,
            action_type="phase_auto_run",
            result_summary=f"自动运行结束：{step_result.get('status')}",
            payload_json={"step_result": step_result},
            is_success=step_result.get("status") == "max_tasks_reached",
        )
    return {"history": history}
