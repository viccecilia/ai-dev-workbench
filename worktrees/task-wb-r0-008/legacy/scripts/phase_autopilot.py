from __future__ import annotations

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
from scripts.task_check_service import assess_task_completion

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "runtime" / "dev_console.db"

def _conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def _get_task(task_code: str) -> dict | None:
    conn = _conn()
    try:
        cur = conn.cursor()
        cur.execute(
            '''
            SELECT task_code, title, description, priority, status,
                   related_files, related_tables, tests_to_run, done_definition
            FROM dev_tasks
            WHERE task_code = ?
            ''',
            (task_code,),
        )
        row = cur.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()

def get_next_runnable_task(phase_code: str) -> dict | None:
    tasks = list_phase_tasks(phase_code)
    for task in tasks:
        if task["status"] in ("done", "skipped"):
            continue
        return task
    return None

def run_single_phase_step(phase_code: str) -> dict:
    phase = get_phase(phase_code)
    if not phase:
        raise ValueError(f"未找到阶段：{phase_code}")

    task_ref = get_next_runnable_task(phase_code)
    if not task_ref:
        add_phase_review(
            phase_code=phase_code,
            review_summary="所有子任务已执行完，待人工/系统做整体验收。",
            pass_flag=False,
            remaining_gaps="请执行阶段整体验收后再决定是否切换到下一阶段。",
        )
        update_phase_status(phase_code, "waiting_review", "")
        return {
            "phase_code": phase_code,
            "status": "waiting_review",
            "message": "当前阶段所有子任务已跑完，等待整体验收。",
        }

    task_code = task_ref["task_code"]
    update_phase_status(phase_code, "running", task_code)
    update_phase_task_status(phase_code, task_code, "running")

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
            "phase_code": phase_code,
            "task_code": task_code,
            "status": "blocked",
            "reason": "task_not_found",
        }

    check = assess_task_completion(task_code)
    score = check.get("score", 0)
    summary = check.get("summary", "")

    if score >= 85:
        update_phase_task_status(phase_code, task_code, "done")
        add_phase_execution_log(
            phase_code=phase_code,
            task_code=task_code,
            action_type="task_completed_by_check",
            result_summary=f"完成度达到 {score}，自动通过。",
            payload_json=check,
            is_success=True,
        )
        return {
            "phase_code": phase_code,
            "task_code": task_code,
            "status": "done",
            "score": score,
            "summary": summary,
            "check": check,
        }

    update_phase_task_status(phase_code, task_code, "pending")
    add_phase_execution_log(
        phase_code=phase_code,
        task_code=task_code,
        action_type="task_needs_execution",
        result_summary=f"完成度仅 {score}，需继续自动修复/人工处理。",
        payload_json=check,
        is_success=False,
    )
    return {
        "phase_code": phase_code,
        "task_code": task_code,
        "status": "needs_execution",
        "score": score,
        "summary": summary,
        "check": check,
    }

def review_phase_completion(phase_code: str) -> dict:
    tasks = list_phase_tasks(phase_code)
    total = len(tasks)
    done = sum(1 for t in tasks if t["status"] == "done")
    pending = sum(1 for t in tasks if t["status"] in ("pending", "running", "blocked"))

    pass_flag = total > 0 and done == total
    review_summary = f"阶段 {phase_code}：总任务 {total}，已完成 {done}，待处理 {pending}。"

    add_phase_review(
        phase_code=phase_code,
        review_summary=review_summary,
        pass_flag=pass_flag,
        remaining_gaps="" if pass_flag else "仍有子任务未完成，暂不建议进入下一阶段。",
    )

    update_phase_status(phase_code, "done" if pass_flag else "waiting_review", "")
    return {
        "phase_code": phase_code,
        "pass_flag": pass_flag,
        "review_summary": review_summary,
        "total": total,
        "done": done,
        "pending": pending,
    }
