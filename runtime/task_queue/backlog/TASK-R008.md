
# TASK-R008

Round: TASK-R008-001-ROUND-ORCHESTRATOR

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-04-29T14:59:58

Prompt Summary:
TASK-R008-001-ROUND-ORCHESTRATOR

目标：
构建 Round Orchestrator，使 Workbench 可以自主完成一个完整 round。

输入：
- CURRENT_BLUEPRINT.md
- PHASE_GOAL.md
- ROUND_GOAL.md

必须实现：

1. Round Intake
读取：
- long term goal
- current phase goal
- current round goal

输出：
runtime/round/ROUND_CONTEXT.json

----------------------------------

2. Task Decomposition
调用 ChatGPT API / planner layer：

自动生成：

runtime/round/
├── ROUND_TASKS.json
├── TASK_GRAPH.json
├── ACCEPTANCE_CRITERIA.json

每个 task 必须包含：

- task_id
- task_goal
- depends_on
- allowed_files
- forbidden_files
- validation_method
- retry_policy

任务数量：
动态生成（通常3~7个）
禁止硬编码固定5个

----------------------------------

3. Round Execution Loop

新增：

scripts/round_orchestrator.py

主循环：

pick_next_task()
↓
execute_task()
↓
validator
↓
commit verification
↓
observer
↓
retry if needed
↓
mark task complete
↓
move next task

----------------------------------

4. Round Goal Checker

新增：

判断：

所有 task completed
≠ round completed

必须验证 round goal 是否真正达成

---------------------
