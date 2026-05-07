from __future__ import annotations

from scripts.snapshot_service import create_snapshot
from scripts.workbench_db import run_execute


def create_milestone(milestone_code: str, title: str, description: str = '', related_task_code: str = '') -> None:
    run_execute(
        """
        INSERT INTO milestone_nodes (milestone_code, title, description, related_task_code, status)
        VALUES (?, ?, ?, ?, 'open')
        """,
        (milestone_code.strip(), title.strip(), description.strip(), related_task_code.strip()),
    )


def complete_milestone_with_snapshot(milestone_code: str, note: str = '') -> tuple[str, str, str]:
    snap_name, zip_path, manifest_path = create_snapshot(
        snapshot_type='milestone',
        related_task_code=milestone_code,
        note=note or f'里程碑完成：{milestone_code}',
    )
    run_execute(
        "UPDATE milestone_nodes SET status='done', snapshot_name=?, completed_at=CURRENT_TIMESTAMP WHERE milestone_code=?",
        (snap_name, milestone_code),
    )
    return snap_name, zip_path, manifest_path
