
# TASK-R008-006B-ALIGN-REPLAN-WITH-ROUND

Round: TASK-R008

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-04-30T11:15:05

Prompt Summary:
TASK-R008-006B-ALIGN-REPLAN-WITH-ROUND

目标：
让 Replan Engine 只服务于 Round Execution，
而不是构建通用任务系统。

必须修改：

1. 去掉：
- tasks/*.json 依赖
- 通用 task loader
- 模拟 execution message

---

2. 改为：

ExecutionEngine.execute(task, strategy)

task 来源：
runtime/round/TASK_GRAPH.json

---

3. strategy 只保留：

- direct_patch
- rerun_execution
- simplify_scope
- abort

---

4. Replan 决策只基于：

- boundary_type
- retry_count

禁止：

- 引入 IDE / OS / dependency 复杂逻辑

---

5. Execution 必须产生：

runtime/artifacts/*

而不是：

"message": "Executed..."

---

6. Orchestrator 必须：

replan → 修改 task graph → 继续 round

---

验收标准：

- 系统仍能 replan ✔
- 但复杂度下降 ✔
- execution 更贴近真实产出 ✔
