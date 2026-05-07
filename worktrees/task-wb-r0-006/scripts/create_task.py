from __future__ import annotations

import sys
from pathlib import Path
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.task_service import create_task

create_task(
    task_code='TASK-WB-001',
    title='初始化 AI 开发工作台',
    epic='EPIC-WB',
    description='建立数据库、任务中心、日志与快照骨架。',
    priority='P1',
    related_files='ui/dev_console.py\nscripts/init_workbench.py',
    related_tables='dev_tasks\ndev_task_logs\nworkbench_state',
    tests_to_run='python scripts/init_workbench.py',
    done_definition='控制台可打开，数据库与任务表正常创建。',
)
print('任务创建成功')
