# V4 瘦身升级说明

## 本次做了什么
- 删除 IDE 垃圾文件与 pycache
- 清空旧 reports / test_reports / snapshots
- 旧数据库与状态文件移入 `legacy/runtime_backup/`
- 旧 phase/autopilot/patch/fix-loop 类脚本移入 `legacy/scripts/`
- 旧 UI 辅助面板移入 `legacy/ui/`
- 旧 round 任务移入 `tasks/archive/`
- 新增 Round / Task Queue / Dashboard / Verification 的最小骨架

## 为什么这样做
目标是让 Workbench 从“历史功能堆叠”变成“母机主干清晰”。

## 现在默认主干
- `ui/dev_console.py`
- `scripts/init_workbench.py`
- `scripts/create_self_dev_tables.py`
- `scripts/workbench_db.py`
- `scripts/runtime_state_service.py`
- `scripts/project_state_service.py`
- `scripts/task_service.py`
- `scripts/task_import_service.py`
- `scripts/round_service.py`
- `scripts/task_queue_service.py`
- `scripts/task_result_service.py`
- `scripts/dashboard_state_service.py`
- `scripts/verification_service.py`
- `scripts/codex_dispatch_service.py`
