
# TASK-R007-002-GOAL-STATE-ENGINE

Round: R007 Product Factory Foundation

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-04-29T09:47:09

Prompt Summary:
执行 TASK-R007-002-GOAL-STATE-ENGINE

唯一目标：
为 Workbench 构建 Goal State Engine，让系统能够判断：

- 我当前在哪
- 当前 task 是否完成
- 当前 phase 是否完成
- 长期目标是否完成
- 是否出现 over-execution
- 是否出现 under-execution
- 下一步是否必须等待 ChatGPT

-----------------------------------
核心问题
-----------------------------------

当前 Workbench 存在：

1. Premature Completion
80米就说完成

2. Over Execution
102米还继续跑

3. Position Blindness
不知道自己当前在哪个阶段

本任务专门解决这些问题。

-----------------------------------
新增模块
-----------------------------------

scripts/goal_state_engine.py

-----------------------------------
输入
-----------------------------------

读取：

runtime/product_docs/ROUND_PLAN.md
runtime/product_docs/TASK_TREE.json
runtime/results/
runtime/product_execution/

-----------------------------------
输出目录
-----------------------------------

runtime/goal_state/

生成：

1. GOAL_STATE.json
2. POSITION_REPORT.md
3. EXECUTION_BOUNDARY.md

-----------------------------------
GOAL_STATE.json 必须包含
-----------------------------------

{
  "long_term_goal": 
