### TASK-WB-R0-004 Task Queue 增加优先级与依赖占位

**Priority:** P1
**Status:** pending
**Agent Type:** backend
**Related Files:** scripts/task_queue_service.py, scripts/task_service.py, scripts/create_self_dev_tables.py, ui/dev_console.py
**Tests to Run:** python -m py_compile scripts/task_queue_service.py
python -m py_compile scripts/task_service.py
**Done Definition:** Task Queue 至少支持按优先级排序，并为 depends_on/preconditions 留出结构，不会让有依赖的任务被提前派发。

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
