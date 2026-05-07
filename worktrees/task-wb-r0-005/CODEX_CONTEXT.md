# CODEX CONTEXT

Generated At: 2026-04-26 18:54:33

## Current Task
- task_code: TASK-WB-R0-005
- title: Codex 结果回传规范化
- description: python -m py_compile scripts/codex_dispatch_service.py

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
- round_code: R000

## Relevant Lessons
- LESSON-0001 | Python service 必须使用 module 模式运行 | 统一使用 python -m scripts.xxx 的方式运行 Workbench service。

## Blueprint Summary
```json
{
  "message": "task_registry.json not found"
}
```

## Execution Rules
- Avoid duplicate imports
- Run verification after code changes
- Write result.json after task completion
- Use python -m scripts.xxx for services
