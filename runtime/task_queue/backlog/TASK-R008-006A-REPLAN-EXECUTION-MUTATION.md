
# TASK-R008-006A-REPLAN-EXECUTION-MUTATION

Round: TASK-R008

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-04-30T10:56:42

Prompt Summary:
TASK-R008-006A-REPLAN-EXECUTION-MUTATION

目标：
让 Replan Engine 的决策真正影响后续 execution，而不是仅记录。

必须实现：

1. Orchestrator 集成：

当 boundary_detected = true 时：

→ 调用 replan_engine
→ 获取：

{
  "adjusted_task": "...",
  "new_strategy": "..."
}

---

2. 修改 execution 行为：

A. task 替换：
原 task → adjusted_task

B. strategy 注入：
ExecutionEngine.execute(task, strategy=...)

---

3. ExecutionEngine 必须支持：

execute(task_id, strategy)

例如：

strategy = "direct_patch"
→ 只修改指定文件

strategy = "alternative_execution"
→ 走不同逻辑

strategy = "rerun_execution"
→ 强制重新执行

---

4. 禁止：

- replan 只写文件
- replan 不影响 execution
- 忽略 adjusted_task

---

5. REPLAN_EXECUTION_LOG.md 必须追加：

- 原 task
- 新 task
- 原 strategy
- 新 strategy
- execution outcome

---

验收标准：

replan 后：
execution 路径必须变化
而不是重复原失败路径
