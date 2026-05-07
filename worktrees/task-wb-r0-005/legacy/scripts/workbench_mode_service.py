from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
STATE_FILE = ROOT / 'runtime' / 'workbench_state.json'

DEFAULT_STATE = {
    'mode': 'local_only',
    'api_enabled': False,
    'current_phase': '',
    'current_task': '',
    'last_updated': '',
}


def load_state() -> dict[str, Any]:
    if STATE_FILE.exists():
        try:
            data = json.loads(STATE_FILE.read_text(encoding='utf-8'))
            merged = DEFAULT_STATE.copy()
            merged.update(data)
            return merged
        except Exception:
            pass
    return DEFAULT_STATE.copy()


def save_state(state: dict[str, Any]) -> dict[str, Any]:
    payload = DEFAULT_STATE.copy()
    payload.update(state)
    payload['last_updated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')
    return payload


def switch_mode(mode: str) -> dict[str, Any]:
    state = load_state()
    mode = (mode or '').strip().lower()
    if mode == 'assist_only':
        state['mode'] = 'assist_only'
        state['api_enabled'] = True
    elif mode == 'full_ai':
        state['mode'] = 'full_ai'
        state['api_enabled'] = True
    else:
        state['mode'] = 'local_only'
        state['api_enabled'] = False
    return save_state(state)


def set_current_context(phase_code: str = '', task_code: str = '') -> dict[str, Any]:
    state = load_state()
    if phase_code is not None:
        state['current_phase'] = phase_code
    if task_code is not None:
        state['current_task'] = task_code
    return save_state(state)
