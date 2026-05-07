# -*- coding: utf-8 -*-
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "runtime" / "dev_console.db"

DEFAULT_PROMPTS = {
    "project_explainer": """请基于我上传的项目压缩包、蓝图文档和（如有）dev_console.db，输出一套可回传到本地 Workbench 的项目说明底稿。

请严格按以下文件名回传内容：

SQL 文件：
1. project_modules.sql
2. project_tables.sql
3. project_flows.sql
4. shared_components.sql

Markdown 文件：
1. PROJECT_OVERVIEW.md
2. MODULE_INDEX.md
3. TABLE_INDEX.md
4. FLOW_INDEX.md
5. SHARED_COMPONENTS.md
6. CURRENT_GAPS.md
7. NEXT_RECOMMENDATION.md

要求：
- SQL 文件内容要能直接导入 SQLite
- Markdown 要基于真实项目，不要编造不存在的模块路径
- 共享组件要重点识别 locations、状态字典、事件字典、时间工具等全局能力
- NEXT_RECOMMENDATION.md 只输出当前最建议优先修改的 1~3 个局部模块，不要给过大的全局方案
""",
    "shared_component_analysis": """请基于我上传的公共能力相关代码和现有底稿，识别项目中的共享组件与重复实现。

请回传：
1. shared_components.sql
2. SHARED_COMPONENTS.md
3. NEXT_RECOMMENDATION.md

要求：
- 明确哪些能力必须收口为共享组件
- 明确哪些旧实现应废弃或迁移
- 特别关注 locations 这类全局输入库，禁止重复造轮子
""",
    "milestone_sync": """请基于我上传的当前项目底稿、最新 docs/project_map 和任务/日志导出，做一次大节点底稿汇总。

请回传：
1. PROJECT_OVERVIEW.md
2. CURRENT_GAPS.md
3. NEXT_RECOMMENDATION.md

要求：
- 总结当前系统达成度
- 列出仍然存在的关键断点
- 只推荐下一阶段最值得优先修改的局部模块
"""
}


def _conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def get_job(job_id: int) -> dict | None:
    conn = _conn()
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM analysis_jobs WHERE id = ?", (job_id,))
        row = cur.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def build_prompt_for_job(job: dict) -> str:
    job_type = job.get("job_type", "")
    base = DEFAULT_PROMPTS.get(job_type, "请基于我上传的文件做结构化分析，并按约定文件名回传 SQL / MD。")
    title = job.get("job_title", "")
    related_task = job.get("related_task", "")
    manifest = job.get("upload_manifest") or ""
    extra = ""
    if manifest:
        try:
            extra = json.dumps(json.loads(manifest), ensure_ascii=False, indent=2)
        except Exception:
            extra = str(manifest)
    parts = [
        f"# Job: {title}",
        f"- job_type: {job_type}",
        f"- related_task: {related_task or '无'}",
        "",
        "## 上传清单",
        extra or "无",
        "",
        "## 分析指令",
        base.strip(),
        "",
        "## 回传要求",
        "请把 SQL / MD 文件分别命名好后返回，我会放入 plus_sync/inbox/<批次目录>/ 中做本地同步。",
    ]
    return "\n".join(parts)
