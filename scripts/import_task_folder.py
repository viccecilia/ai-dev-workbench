# -*- coding: utf-8 -*-
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path
import sys
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

THIS_FILE = Path(__file__).resolve()
PROJECT_ROOT = THIS_FILE.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.phase_goal_service import (
    ensure_phase_tables,
    get_phase,
    create_phase_goal,
    add_phase_task,
)

from scripts.task_import_service import (
    import_tasks_from_markdown,
    parse_task_markdown,
)

DB_PATH = PROJECT_ROOT / "runtime" / "dev_console.db"


def _conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _ensure_phase(phase_code: str, phase_name: str) -> None:
    ensure_phase_tables()
    row = get_phase(phase_code)
    if row:
        return
    create_phase_goal(
        phase_code=phase_code,
        phase_name=phase_name,
        goal_summary=f"{phase_name} 自动导入阶段",
        done_definition=f"{phase_name} 阶段任务完成",
        priority="P0",
        auto_mode="semi_auto",
        allowed_paths=[],
        forbidden_paths=[],
        max_rounds=2,
    )


def _clear_phase_tasks(phase_code: str) -> None:
    conn = _conn()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM phase_goal_tasks WHERE phase_code=?", (phase_code,))
        conn.commit()
    finally:
        conn.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--task-dir", required=True, help="任务文件夹，例如 tasks/p0_publish_chain")
    parser.add_argument("--phase-code", default="PHASE-P0-PUBLISH")
    parser.add_argument("--phase-name", default="P0 Publish Chain")
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--clear-phase", action="store_true")
    args = parser.parse_args()

    task_dir = (PROJECT_ROOT / args.task_dir).resolve()
    if not task_dir.exists():
        raise FileNotFoundError(f"任务文件夹不存在: {task_dir}")

    md_files = sorted(task_dir.glob("*.md"))
    if not md_files:
        raise FileNotFoundError(f"任务文件夹中未找到 md 文件: {task_dir}")

    _ensure_phase(args.phase_code, args.phase_name)

    if args.clear_phase:
        _clear_phase_tasks(args.phase_code)

    imported = []
    seq = 1

    for md_file in md_files:
        # 先让 task_import_service 负责真正入库
        result = import_tasks_from_markdown(md_file, overwrite=args.overwrite)

        # 再解析一次，取出 task_code 并挂到 phase
        parsed_tasks = parse_task_markdown(md_file)
        for task in parsed_tasks:
            task_code = task["task_code"]
            add_phase_task(
                phase_code=args.phase_code,
                task_code=task_code,
                sequence_no=seq,
                dependency_tasks=[],
                auto_mode="semi_auto",
                status="pending",
            )
            imported.append((md_file.name, task_code))
            seq += 1

    print("====== IMPORT TASK FOLDER RESULT ======")
    print(f"phase_code={args.phase_code}")
    print(f"task_dir={task_dir}")
    print(f"imported_count={len(imported)}")
    for name, task_code in imported:
        print(f"- {name} -> {task_code}")


if __name__ == "__main__":
    main()