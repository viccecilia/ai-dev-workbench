
# TASK-R008-007-REPLAN-TRIGGER-PRECISION

Round: TASK-R008

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-04-30T11:29:55

Prompt Summary:
TASK-R008-007-REPLAN-TRIGGER-PRECISION

目标：
让 Replan 不再基于 Exception，
而是基于“真实失败信号”。

必须实现：

1. 引入 Validator 判断：

execution_result → validator → pass / fail

只有 fail → 才进入 replan

---

2. 区分三种失败：

A. execution_error（代码异常）
B. validation_fail（结果不符合）
C. artifact_missing（没有产物）

---

3. Replan 触发条件：

if validation_fail OR artifact_missing:
    → replan

if execution_error:
    → retry（先不 replan）

---

4. 禁止：

- 所有 Exception 都直接 replan
- 没有 validator 就 replan

---

5. ROUND_RESULT.json 必须区分：

{
  "execution_error": [],
  "validation_fail": [],
  "artifact_missing": []
}
