
# TASK-R008-BASE-006-SAFE-CORE-MODIFICATION-WITH-ROLLBACK

Round: TASK-R008

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-04-30T15:38:16

Prompt Summary:
TASK-R008-BASE-006-SAFE-CORE-MODIFICATION-WITH-ROLLBACK

目标：
允许 AI 修改核心文件，但必须建立修改前快照、修改后扫描、可回档机制。

必须实现：

1. 新增修改等级：

LEVEL 1 safe:
- runtime/*

LEVEL 2 controlled:
- scripts/test_*
- scripts/tool_call_action_applier.py

LEVEL 3 core:
- scripts/*.py
- ui/*.py
- runtime/*.py

---

2. local_action_runner.py 增加 --mode 参数：

--mode safe
--mode controlled
--mode core

默认 safe。

只有 --mode core 时，才允许修改核心 scripts/*.py。

---

3. 每次 core 修改前必须自动备份：

runtime/backups/<task_id>/<timestamp>/<原路径>

例如：

runtime/backups/TASK-R008-BASE-006/20260430_153000/scripts/local_action_runner.py

---

4. 每次 core 修改后必须生成 diff 报告：

runtime/action_apply/CORE_CHANGE_REPORT.json

包含：

{
  "task_id": "...",
  "mode": "core",
  "changed_files": [],
  "backup_paths": [],
  "before_hash": {},
  "after_hash": {},
  "verified_exists": true/false
}

---

5. 新增回档脚本：

scripts/rollback_last_core_change.py

功能：
- 读取最近一次 CORE_CHANGE_REPORT.json
- 将 backup 文件复制回原路径
- 生成：

runtime/action_apply/ROLLBACK_RESULT.json

---

6. tool_cal
