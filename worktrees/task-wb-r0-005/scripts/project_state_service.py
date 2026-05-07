from __future__ import annotations

import json
from typing import Any

from scripts.workbench_db import run_execute, run_query


def set_state(key: str, value: Any) -> None:
    text = json.dumps(value, ensure_ascii=False)
    run_execute(
        """
        INSERT INTO workbench_state(state_key, state_value, updated_at)
        VALUES (?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(state_key) DO UPDATE SET
            state_value=excluded.state_value,
            updated_at=CURRENT_TIMESTAMP
        """,
        (key, text),
    )


def get_state(key: str, default: Any = None) -> Any:
    rows = run_query('SELECT state_value FROM workbench_state WHERE state_key = ? LIMIT 1', (key,))
    if not rows:
        return default
    try:
        return json.loads(rows[0]['state_value'])
    except Exception:
        return default


def get_current_project_root() -> str:
    return str(get_state('current_project_root', ''))
