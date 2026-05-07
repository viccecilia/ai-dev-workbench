
from __future__ import annotations

from scripts.phase_goal_service import list_phases
from scripts.phase_task_planner import plan_phase_tasks_from_dev_tasks

DEFAULT_PREFIX_MAP = {
    "PHASE-P0": "TASK-P0-",
    "PHASE-P1": "TASK-P1-",
    "PHASE-P2": "TASK-P2-",
    "PHASE-P3": "TASK-P3-",
}


def autobind_all_phases() -> dict:
    phases = list_phases()
    results = []
    for phase in phases:
        code = phase["phase_code"]
        prefix = DEFAULT_PREFIX_MAP.get(code)
        if not prefix:
            continue
        results.append(plan_phase_tasks_from_dev_tasks(code, prefix))
    return {"results": results}
