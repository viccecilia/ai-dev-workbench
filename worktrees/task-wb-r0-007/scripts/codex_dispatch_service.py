from __future__ import annotations

import json
import shutil
from pathlib import Path

from scripts.runtime_state_service import append_runtime_log, set_runtime_state
from scripts.task_queue_service import mark_task_running
from scripts.workbench_db import run_execute, run_query


FINAL_STATUSES = {"passed", "failed", "partial", "codex_done"}
ACTIVE_STATUSES = {"running", "verifying"}


def _normalize_task_folder_name(task_code: str) -> str:
    return task_code.lower().replace("_", "-")


def _get_next_dispatchable_task(round_code: str) -> dict | None:
    """
    只允许 pending / queued 的 task 被 dispatch。
    passed / failed / partial / codex_done / running / verifying 都不能再次派发。
    """
    rows = run_query(
        """
        SELECT
            id,
            task_code,
            round_code,
            title,
            status,
            agent_type
        FROM dev_tasks
        WHERE round_code = ?
          AND status IN ('pending', 'queued')
        ORDER BY
            CASE priority
                WHEN 'high' THEN 1
                WHEN 'medium' THEN 2
                WHEN 'low' THEN 3
                ELSE 9
            END,
            id ASC
        LIMIT 1
        """,
        (round_code,),
    )

    return dict(rows[0]) if rows else None


def _has_existing_active_run(task_code: str) -> bool:
    rows = run_query(
        """
        SELECT id
        FROM task_runs
        WHERE task_code = ?
          AND status IN ('running', 'verifying')
        LIMIT 1
        """,
        (task_code,),
    )
    return bool(rows)


def _create_plain_worktree(
    workspace_root: str | Path,
    task_code: str,
) -> Path:
    workspace_root_path = Path(workspace_root).resolve()
    worktrees_root = workspace_root_path / "worktrees"
    worktrees_root.mkdir(parents=True, exist_ok=True)

    task_folder_name = _normalize_task_folder_name(task_code)
    worktree_path = worktrees_root / task_folder_name

    if not worktree_path.exists():
        shutil.copytree(
            workspace_root_path,
            worktree_path,
            ignore=shutil.ignore_patterns(
                "worktrees",
                "__pycache__",
                ".idea",
                "runtime",
                "archives",
                "*.db",
                "*.log",
            ),
        )

    return worktree_path


def _insert_task_run(
    task: dict,
    worker_ref: str,
    branch_name: str,
    worktree_path: str,
) -> int:
    task_code = task["task_code"]

    run_no_rows = run_query(
        """
        SELECT COALESCE(MAX(run_no), 0) + 1 AS next_run_no
        FROM task_runs
        WHERE task_code = ?
        """,
        (task_code,),
    )

    next_run_no = run_no_rows[0]["next_run_no"] if run_no_rows else 1

    return run_execute(
        """
        INSERT INTO task_runs(
            task_code,
            run_no,
            status,
            agent_type,
            worker_ref,
            branch_name,
            worktree_path,
            started_at,
            summary
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP, ?)
        """,
        (
            task_code,
            next_run_no,
            "running",
            (task["agent_type"] if "agent_type" in task.keys() and task["agent_type"] else "general"),
            worker_ref,
            branch_name,
            worktree_path,
            "dispatched",
        ),
    )


def dispatch_next_task(
    round_code: str,
    workspace_root: str | Path,
    worker_ref: str = "codex-worker-1",
) -> dict | None:
    task = _get_next_dispatchable_task(round_code)

    if not task:
        append_runtime_log(
            round_code=round_code,
            action_type="dispatch_idle",
            message="no pending or queued tasks",
        )
        print(f"[DISPATCH IDLE] no pending/queued tasks for {round_code}")
        return None

    task_code = task["task_code"]
    current_status = task["status"]

    if current_status in FINAL_STATUSES or current_status in ACTIVE_STATUSES:
        append_runtime_log(
            round_code=round_code,
            task_code=task_code,
            action_type="dispatch_skipped",
            message=f"task status is not dispatchable: {current_status}",
        )
        print(f"[SKIP] {task_code} status={current_status}")
        return None

    if _has_existing_active_run(task_code):
        append_runtime_log(
            round_code=round_code,
            task_code=task_code,
            action_type="dispatch_skipped",
            message="task already has active running/verifying run",
        )
        print(f"[SKIP] {task_code} already has active run")
        return None

    branch_name = f"{round_code.lower()}-{task_code.lower()}"
    worktree_path_obj = _create_plain_worktree(workspace_root, task_code)
    worktree_path = str(worktree_path_obj)

    mark_task_running(task_code)

    run_id = _insert_task_run(
        task=task,
        worker_ref=worker_ref,
        branch_name=branch_name,
        worktree_path=worktree_path,
    )

    payload = {
        "run_id": run_id,
        "branch_name": branch_name,
        "worktree_path": worktree_path,
        "worker_ref": worker_ref,
        "dispatch_mode": "plain_copy_worktree",
    }

    set_runtime_state(
        "running",
        round_code=round_code,
        task_code=task_code,
        current_action="dispatched_to_codex",
        progress_pct=10,
        message=f"{task_code} dispatched",
        payload=payload,
    )

    append_runtime_log(
        round_code=round_code,
        task_code=task_code,
        action_type="dispatch",
        message="task dispatched to codex",
        payload=payload,
    )

    print(f"[DISPATCHED] {task_code} -> {worktree_path}")

    return {
        "run_id": run_id,
        "task_code": task_code,
        "branch_name": branch_name,
        "worktree_path": worktree_path,
        "worker_ref": worker_ref,
    }