# CODEX CONTEXT

Generated At: 2026-04-26 18:28:35

## Current Task
- task_code: TASK-WB-R0-004
- title: Task Queue 增加优先级与依赖占位
- description: python -m py_compile scripts/task_service.py

## 任务目的
当前队列仅按导入顺序跑，不足以支撑母机后续多线程调度。

## 具体要求
1. 给任务表补充依赖字段占位，例如 `depends_on` 或 `preconditions`。
2. 队列排序至少考虑：
   - priority
   - queue_order
   - depends_on 是否已满足
3. `get_next_pending_task()` 需要跳过未满足依赖的任务。
4. UI 至少能看到 priority 与依赖摘要。

## 验收点
- P0 任务优先于 P1/P2。
- 被依赖任务未完成时，下游任务不会被派发。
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
