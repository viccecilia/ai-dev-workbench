# scripts/openai_client.py

import json
from pathlib import Path
from datetime import datetime

STATE_FILE = Path("runtime/workbench_state.json")


def _load_state():
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"api_enabled": False, "mode": "local_only"}


def is_api_enabled():
    state = _load_state()
    return bool(state.get("api_enabled", False))


def get_mode():
    state = _load_state()
    return state.get("mode", "local_only")


def ask_llm(prompt: str):
    """
    所有 AI 调用必须经过这里
    """

    if not is_api_enabled():
        raise RuntimeError(
            "❌ API 已关闭。请在 dev_console 中开启 API 或切换模式。"
        )

    mode = get_mode()

    if mode == "local_only":
        raise RuntimeError(
            "❌ 当前为 Local Only 模式，不允许调用 AI。"
        )

    # 如果未来重新接入 API，在这里写
    raise RuntimeError(
        "⚠ 当前版本未启用 OpenAI API，仅作为开关控制演示。"
    )