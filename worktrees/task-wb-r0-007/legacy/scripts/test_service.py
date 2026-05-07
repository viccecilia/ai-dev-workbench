from __future__ import annotations

import subprocess
from datetime import datetime

from scripts.doc_journal_service import write_daily_event
from scripts.project_state_service import get_current_project_root
from scripts.workbench_db import run_execute


def run_test_command(test_name: str, command: str, task_code: str = '', test_scope: str = 'manual') -> int:
    run_code = f"TEST-{datetime.now():%Y%m%d-%H%M%S}"
    proc = subprocess.run(command, shell=True, capture_output=True, text=True)
    result = 'passed' if proc.returncode == 0 else 'failed'
    summary = (proc.stdout or proc.stderr or '').strip()[:1000]
    run_id = run_execute(
        """
        INSERT INTO test_runs(run_code, task_code, test_name, test_scope, result, summary, command, stdout, stderr, return_code)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (run_code, task_code, test_name, test_scope, result, summary, command, proc.stdout, proc.stderr, proc.returncode),
    )
    root = get_current_project_root()
    if root:
        write_daily_event(root, 'test_run', f'测试执行：{test_name}', f'命令：`{command}`\n\n结果：{result}\n\n摘要：\n\n```\n{summary}\n```', task_code=task_code)
    return run_id
