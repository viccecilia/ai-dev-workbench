# -*- coding: utf-8 -*-
from __future__ import annotations

import json
import shutil
import sqlite3
from datetime import datetime
from pathlib import Path

from scripts.ai_job_builder import build_prompt_for_job, get_job

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "runtime" / "dev_console.db"
UPLOAD_ROOT = ROOT / "plus_sync" / "upload"
PROJECT_MAP_DIR = ROOT / "docs" / "project_map"
DOCS_DIR = ROOT / "docs"

def _safe_write(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")

def _copy_if_exists(src: Path, dst: Path):
    if src.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        return True
    return False

def export_plus_batch(job_id: int) -> dict:
    job = get_job(job_id)
    if not job:
        raise ValueError(f"未找到 analysis_jobs.id={job_id}")

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    batch_name = f"{ts}_{job['job_type']}"
    batch_dir = UPLOAD_ROOT / batch_name
    batch_dir.mkdir(parents=True, exist_ok=True)

    prompt_text = build_prompt_for_job(job)
    _safe_write(batch_dir / "prompt.txt", prompt_text)

    # 导出 manifest
    manifest_obj = {}
    raw_manifest = job.get("upload_manifest") or ""
    if raw_manifest:
        try:
            manifest_obj = json.loads(raw_manifest)
        except Exception:
            manifest_obj = {"raw_manifest": str(raw_manifest)}
    _safe_write(batch_dir / "upload_manifest.json", json.dumps(manifest_obj, ensure_ascii=False, indent=2))

    copied = []

    # 导出 docs/project_map
    if PROJECT_MAP_DIR.exists():
        project_map_export = batch_dir / "docs_project_map"
        project_map_export.mkdir(parents=True, exist_ok=True)
        for p in PROJECT_MAP_DIR.glob("*.md"):
            shutil.copy2(p, project_map_export / p.name)
            copied.append(str(project_map_export / p.name))

    # 导出 docs 根目录中的关键 md
    for name in [
        "dev_tasks_master.md",
        "dev_tasks_master_v2_full.md",
        "PLUS_SYNC_README.md",
        "TASK_IMPORT_FORMAT.md",
    ]:
        if _copy_if_exists(DOCS_DIR / name, batch_dir / "docs_root" / name):
            copied.append(str(batch_dir / "docs_root" / name))

    # 导出数据库路径说明，不直接复制大库时也能看
    db_meta = {
        "db_path": str(DB_PATH),
        "note": "如需要，可手动把 runtime/dev_console.db 一并上传到 ChatGPT Plus。",
    }
    _safe_write(batch_dir / "db_meta.json", json.dumps(db_meta, ensure_ascii=False, indent=2))

    readme = f"""# Plus 上传包

批次名：{batch_name}
job_id：{job_id}
job_title：{job['job_title']}

## 本包内容
- prompt.txt
- upload_manifest.json
- docs_project_map/
- docs_root/（若存在）
- db_meta.json

## 使用方式
1. 打开 prompt.txt
2. 按提示把本批次相关文件上传到 ChatGPT Plus
3. 让 ChatGPT Plus 回传约定的 SQL / MD 文件
4. 把回传文件放到 plus_sync/inbox/<你的批次目录>/ 下
5. 回到 Workbench 点击“同步 Plus 回传结果”
"""
    _safe_write(batch_dir / "README.txt", readme)

    return {
        "job_id": job_id,
        "batch_name": batch_name,
        "batch_dir": str(batch_dir),
        "copied_files_count": len(copied),
        "copied_files": copied[:20],
    }
