### TASK-WB-R0-005 Codex 结果回传规范化

**Priority:** P1
**Status:** pending
**Agent Type:** backend
**Related Files:** scripts/task_result_service.py, scripts/codex_dispatch_service.py, docs/WORKBENCH_V4_MASTER_MANUAL.md
**Tests to Run:** python -m py_compile scripts/task_result_service.py
python -m py_compile scripts/codex_dispatch_service.py
**Done Definition:** Codex 执行结果具备统一 result contract：task_code、run_id、result_status、files_changed、self_check、error_text、result_json。

## 任务目的
没有统一结果协议，Workbench 就无法稳定验收和展示状态。

## 具体要求
1. 明确 `task_result_service.save_task_result()` 为唯一入库入口。
2. 给 `codex_dispatch_service.py` 补充任务运行记录与结果回传示例。
3. 增加 `docs/WORKBENCH_V4_MASTER_MANUAL.md` 中的结果协议说明。
4. 允许 result_json 挂载额外字段，例如 patch_summary、worker_ref、worktree_path。

## 验收点
- 每个 task 完成后都能形成统一结果记录。
- 后续 Verification 和 Dashboard 都能读懂。
