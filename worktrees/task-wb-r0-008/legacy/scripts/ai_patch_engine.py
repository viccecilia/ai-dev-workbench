from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "runtime" / "dev_console.db"
PROJECT_MAP_DIR = ROOT / "docs" / "project_map"

def _conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def _read_md(name: str) -> str:
    path = PROJECT_MAP_DIR / name
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8", errors="ignore")

def _get_top_modules(limit: int = 10) -> list[dict[str, Any]]:
    conn = _conn()
    try:
        cur = conn.cursor()
        cur.execute(
            '''
            SELECT module_code, module_name, module_type, file_path, summary
            FROM project_modules
            ORDER BY id DESC
            LIMIT ?
            ''',
            (limit,),
        )
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()

def build_patch_task_context(target_file: str = "", task_title: str = "") -> dict[str, Any]:
    return {
        "task_title": task_title,
        "target_file": target_file,
        "project_overview": _read_md("PROJECT_OVERVIEW.md")[:3000],
        "next_recommendation": _read_md("NEXT_RECOMMENDATION.md")[:3000],
        "shared_components": _read_md("SHARED_COMPONENTS.md")[:2000],
        "top_modules": _get_top_modules(20),
    }

def build_patch_prompt(task_title: str, target_file: str, current_code: str) -> str:
    ctx = build_patch_task_context(target_file=target_file, task_title=task_title)
    return f'''你现在是本地 AI IDE 的 patch 生成器。

## 当前任务
{task_title or "未提供"}

## 目标文件
{target_file or "未提供"}

## 项目摘要
{ctx["project_overview"]}

## 当前建议修改
{ctx["next_recommendation"]}

## 共享组件摘要
{ctx["shared_components"]}

## 当前文件代码
```python
{current_code}
```

请输出一个 JSON，字段必须如下：
{{
  "patch_type": "replace_file",
  "target_file": "{target_file}",
  "summary": "一句话说明这次修改做什么",
  "risk_level": "low|medium|high",
  "new_code": "完整新文件代码"
}}

要求：
1. 不要编造不存在的模块路径。
2. 优先复用共享组件，不要重复造 locations/status_dict/event_type 之类的平行实现。
3. 直接返回 JSON，不要加解释文字。
'''
def parse_patch_json(text: str) -> dict[str, Any]:
    text = text.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        if len(lines) >= 3:
            text = "\n".join(lines[1:-1])
    return json.loads(text)
