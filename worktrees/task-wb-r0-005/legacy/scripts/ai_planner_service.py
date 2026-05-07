from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from scripts.openai_client import get_openai_client

PLANNER_SYSTEM_PROMPT = """
你是 AI Dev Workbench 的任务规划器。
你的职责：
1. 根据当前任务、相关文件、相关表、完成定义，输出结构化实施计划。
2. 不直接输出大段无约束代码。
3. 优先输出最小可行修改路径。
4. 输出必须为 JSON。
""".strip()


def build_task_context(task: dict[str, Any], project_root: str = "") -> str:
    parts = [
        f"任务编号: {task.get('task_code','')}",
        f"标题: {task.get('title','')}",
        f"模块: {task.get('epic','')}",
        f"优先级: {task.get('priority','')}",
        f"描述: {task.get('description','')}",
        f"相关文件: {task.get('related_files','')}",
        f"相关表: {task.get('related_tables','')}",
        f"测试: {task.get('tests_to_run','')}",
        f"完成定义: {task.get('done_definition','')}",
    ]
    if project_root:
        parts.append(f"项目根目录: {project_root}")
    return "\n".join(parts)


def generate_task_plan(task: dict[str, Any], project_root: str = "", model: str = "gpt-5") -> dict[str, Any]:
    client = get_openai_client()
    user_prompt = f"""
请根据以下任务生成实施计划，返回 JSON：

{build_task_context(task, project_root)}

JSON 结构：
{{
  "goal_summary": "",
  "risks": [""],
  "files_to_touch": [""],
  "tables_to_touch": [""],
  "implementation_steps": [""],
  "tests_to_run": [""],
  "acceptance_checks": [""],
  "next_action": ""
}}
""".strip()

    response = client.responses.create(
        model=model,
        input=[
            {"role": "system", "content": PLANNER_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        text={"format": {"type": "json_object"}},
    )
    return json.loads(response.output_text)


def generate_plan(task: dict[str, Any], project_root: str = "", model: str = "gpt-5") -> dict[str, Any]:
    """
    兼容旧调用名称。
    UI 或测试代码里如果还在调用 generate_plan()，统一转到 generate_task_plan()。
    """
    return generate_task_plan(task=task, project_root=project_root, model=model)


def save_plan_to_file(plan: dict[str, Any], path: str | Path) -> None:
    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")


def generate_plan(task: dict[str, Any], project_root: str = "", model: str = "gpt-5") -> dict[str, Any]:
    return generate_task_plan(task=task, project_root=project_root, model=model)

if __name__ == "__main__":

    task = {
        "task_code": "TASK-P0-006",
        "title": "启用 dispatch_assignments 作为唯一正式派车事实表",
        "description": """
系统需要将正式派车统一落表 dispatch_assignments，
并同步 orders.assigned_driver_id 与 order_execution_events。
""",
    }

    plan = generate_task_plan(task)

    print(plan)