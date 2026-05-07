
from __future__ import annotations

from scripts.phase_goal_service import ensure_phase_tables, create_phase_goal, list_phases
from scripts.phase_task_planner import plan_phase_tasks_from_dev_tasks

DEFAULT_PHASES = [
    {
        "phase_code": "PHASE-P0",
        "phase_name": "P0 四端主链路打通",
        "goal_summary": "从旅行社下单开始，把四端主链路打通，统一 qid / order_id / order_code 思路，四端主要环节无致命 bug。",
        "done_definition": "旅行社端能创建并发布订单；车公司端能接单并派车；司机端能读取任务并执行节点；平台端能查看状态；orders / order_pool / dispatch_assignments / order_execution_events 数据一致。",
        "priority": "P0",
        "auto_mode": "semi_auto",
        "prefix": "TASK-P0-",
        "max_rounds": 2,
    }
]


def ensure_default_phases() -> dict:
    ensure_phase_tables()
    existing = {p["phase_code"] for p in list_phases()}
    created = []
    bound = []

    for item in DEFAULT_PHASES:
        phase_code = item["phase_code"]
        if phase_code not in existing:
            create_phase_goal(
                phase_code=phase_code,
                phase_name=item["phase_name"],
                goal_summary=item["goal_summary"],
                done_definition=item["done_definition"],
                priority=item["priority"],
                auto_mode=item["auto_mode"],
                allowed_paths=[],
                forbidden_paths=[],
                max_rounds=item["max_rounds"],
            )
            created.append(phase_code)

        bind_result = plan_phase_tasks_from_dev_tasks(phase_code, item["prefix"])
        bound.append(bind_result)

    return {
        "created_phases": created,
        "bound_results": bound,
    }
