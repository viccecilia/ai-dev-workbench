from __future__ import annotations

import json

from scripts.task_service import update_task_status
from scripts.workbench_db import run_execute


def save_task_result(task_code: str, run_id: int | None, result_status: str, files_changed: list[str] | None = None, self_check: dict | None = None, error_text: str = '', result_payload: dict | None = None) -> None:
    run_execute(
        'INSERT INTO task_results(task_code, run_id, result_status, files_changed, self_check, error_text, result_json) VALUES (?, ?, ?, ?, ?, ?, ?)',
        (task_code, run_id, result_status, json.dumps(files_changed or [], ensure_ascii=False), json.dumps(self_check or {}, ensure_ascii=False), error_text, json.dumps(result_payload or {}, ensure_ascii=False)),
    )
    if result_status == 'codex_done':
        update_task_status(task_code, 'codex_done')
