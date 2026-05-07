
# TASK-R008-009-FORCE-REAL-EXECUTION

Round: TASK-R008

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-04-30T11:55:55

Prompt Summary:
TASK-R008-009-FORCE-REAL-EXECUTION

目标：
让 ExecutionEngine 产生真实文件输出，而不是仅保存 API 响应。

必须实现：

1. 在 ExecutionEngine.execute() 中强制：

创建：

runtime/artifacts/{task_id}_output.txt

内容：

"REAL_EXECUTION_SUCCESS"

---

2. Orchestrator 执行后：

必须检查：

os.path.exists("runtime/artifacts/...")

---

3. 如果不存在：

写入：

runtime/round/ROUND_RESULT.json

{
  "round_status": "failed",
  "reason": "no_real_execution_detected"
}

---

4. 新增：

runtime/artifacts/ 目录（必须存在）

---

5. 禁止：

- 只写 API_RESPONSE.md
- 只写 execution_engine_result.json
- 返回 success 但没有文件
