# -*- coding: utf-8 -*-
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "runtime" / "dev_console.db"

def _conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def enqueue_plus_job(job_type: str, job_title: str, trigger_source: str = "", related_task: str = "", priority: str = "P1", upload_manifest: dict | None = None) -> int:
    conn = _conn()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO analysis_jobs(
                job_type, job_title, trigger_source, related_task, priority,
                requires_plus, status, upload_manifest
            ) VALUES (?, ?, ?, ?, ?, 1, 'pending', ?)
            """,
            (job_type, job_title, trigger_source, related_task, priority, json.dumps(upload_manifest or {}, ensure_ascii=False)),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()

def list_plus_jobs(status: str = "") -> list[dict]:
    conn = _conn()
    try:
        cur = conn.cursor()
        if status:
            cur.execute("SELECT * FROM analysis_jobs WHERE requires_plus = 1 AND status = ? ORDER BY id DESC", (status,))
        else:
            cur.execute("SELECT * FROM analysis_jobs WHERE requires_plus = 1 ORDER BY id DESC")
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()

def mark_job_done(job_id: int, batch_name: str = "", sync_summary: str = "") -> None:
    conn = _conn()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            UPDATE analysis_jobs
            SET status = 'done',
                inbox_batch_name = ?,
                sync_summary = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (batch_name, sync_summary, job_id),
        )
        conn.commit()
    finally:
        conn.close()

def seed_default_jobs() -> None:
    defaults = [
        (
            "project_explainer",
            "首次项目说明底稿生成",
            "initial_scan",
            "",
            "P0",
            {
                "建议上传": ["项目压缩包 zip", "docs/ 蓝图文档", "runtime/dev_console.db（可选）"],
                "期待回传": ["project_modules.sql", "project_tables.sql", "project_flows.sql", "shared_components.sql", "PROJECT_OVERVIEW.md", "MODULE_INDEX.md", "TABLE_INDEX.md", "FLOW_INDEX.md", "SHARED_COMPONENTS.md", "CURRENT_GAPS.md", "NEXT_RECOMMENDATION.md"],
            },
        ),
        (
            "shared_component_analysis",
            "共享组件识别与去重分析",
            "duplicate_component_detected",
            "",
            "P1",
            {
                "建议上传": ["涉及公共能力的目录或文件", "现有 docs/project_map"],
                "期待回传": ["shared_components.sql", "SHARED_COMPONENTS.md", "NEXT_RECOMMENDATION.md"],
            },
        ),
        (
            "milestone_sync",
            "大节点底稿汇总",
            "milestone",
            "",
            "P1",
            {
                "建议上传": ["当前项目压缩包", "最新 docs/project_map", "任务清单与日志导出"],
                "期待回传": ["PROJECT_OVERVIEW.md", "CURRENT_GAPS.md", "NEXT_RECOMMENDATION.md"],
            },
        ),
    ]
    existing = {j["job_title"] for j in list_plus_jobs()}
    for job_type, title, source, task, priority, manifest in defaults:
        if title not in existing:
            enqueue_plus_job(job_type, title, source, task, priority, manifest)

if __name__ == "__main__":
    seed_default_jobs()
    print("已生成默认 Plus 分析任务。")
