# -*- coding: utf-8 -*-
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "docs"
REPORTS_DIR = ROOT / "reports"
RUNTIME_DIR = ROOT / "runtime"


def _ensure_dirs() -> None:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)


def _safe_json(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=2, default=str)


def build_executor_markdown(result: dict[str, Any]) -> str:
    phase_code = result.get("phase_code", "")
    current_task_code = result.get("current_task_code", "")
    inner = result.get("result", {}) or {}
    target_file = inner.get("target_file", "")
    ok = inner.get("ok", False)

    return f"""# EXECUTOR RUN REPORT

## 时间
{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

## 概览
- phase_code: {phase_code}
- current_task_code: {current_task_code}
- ok: {ok}
- target_file: {target_file}

## 原始结果
```json
{_safe_json(result)}
```
"""


def write_executor_logs(result: dict[str, Any]) -> dict[str, str]:
    _ensure_dirs()
    now = datetime.now().strftime("%Y%m%d_%H%M%S")
    json_path = REPORTS_DIR / f"executor_run_{now}.json"
    md_path = REPORTS_DIR / f"executor_run_{now}.md"

    json_path.write_text(_safe_json(result), encoding="utf-8")
    md_path.write_text(build_executor_markdown(result), encoding="utf-8")

    latest_path = RUNTIME_DIR / "latest_executor_result.json"
    latest_path.write_text(_safe_json(result), encoding="utf-8")

    return {
        "json_report": str(json_path),
        "md_report": str(md_path),
        "latest_json": str(latest_path),
    }
