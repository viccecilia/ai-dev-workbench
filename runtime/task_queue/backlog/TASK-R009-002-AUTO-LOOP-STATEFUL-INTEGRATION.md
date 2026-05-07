
# TASK-R009-002-AUTO-LOOP-STATEFUL-INTEGRATION

Round: REAL_VALIDATION_ROUND_001

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-05-02T20:14:28

Prompt Summary:
# TASK-R009-002-AUTO-LOOP-STATEFUL-INTEGRATION

## 目标

把 scripts/auto_loop.py 从无状态 task_queue.txt 模式，升级为 stateful_queue.json 驱动模式。

当前已有：
- scripts/queue_state_manager.py
- runtime/task_queue/stateful_queue.json
- scripts/execution_engine_switch.py
- runtime/execution_engine/<TASK_ID>/execution_engine_result.json

本任务只做状态队列集成，不做新 UI，不改底层执行器，不改 LLM 调用逻辑。

---

## 必须实现

### 1. auto_loop.py 不再以 task_queue.txt 作为主入口

允许保留兼容逻辑，但主流程必须改为：

```text
读取 runtime/task_queue/stateful_queue.json
选择第一个 pending task
标记为 running
调用 execution_engine_switch.py 执行
读取 execution_engine_result.json
根据结果更新 task 状态
