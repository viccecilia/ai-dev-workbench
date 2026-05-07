# ROUND-001 GOAL

## 本轮目标
修复 Workbench 调度层，让 `run_phase_executor.py` 真正执行你指定的 `PHASE-P0-PUBLISH`，不再继续跑旧的 `PHASE-P0 / TASK-P0-001`。

## 当前现象
你已经成功把 `tasks/p0_publish_chain` 的 4 个任务导入到：

```text
PHASE-P0-PUBLISH
```

但执行：

```bash
python scripts/run_phase_executor.py --phase-code PHASE-P0-PUBLISH
```

之后，输出仍显示：

```text
phase_code = PHASE-P0
current_task_code = TASK-P0-001
```

说明：
- 任务导入已通
- 执行器 phase 切换未通
- 当前最大阻塞点是 Workbench 自己的调度层

## 本轮成功标准
输出应变为：

```text
phase_code = PHASE-P0-PUBLISH
current_task_code = TASK-P0-PUB-002
```

## 本轮停止条件
满足以下任一条件即停止，交给 Plus 复核：

1. 成功读到 `PHASE-P0-PUBLISH`
2. 成功读到 `TASK-P0-PUB-002`
3. 出现新的导入/执行异常
4. 执行器仍反复回落到旧 phase

## 本轮之后的下一步
本轮通过后，再进入：
- publish_to_pool 主链路修复
- 车公司端任务日历 Round-001
