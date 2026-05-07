
# TASK-R008-BASE-008A-PATCH-AUTO-APPLY-HOOK

Round: TASK-R008

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-04-30T17:56:51

Prompt Summary:
TASK-R008-BASE-008A-PATCH-AUTO-APPLY-HOOK

目标：
在 API_RESPONSE.md 写入完成后，立刻自动调用 tool_call_action_applier.py。

只允许操作：
- scripts/codex_execution_artifact_service.py
- scripts/codex_result_service.py
- scripts/execution_engine_switch.py

步骤：

1. 在上述文件中定位 API_RESPONSE.md 的写入代码：
   例如：
   open(..., "w").write(...)
   或 Path(...).write_text(...)
   找到 api_response_path（或等价变量）

2. 在写入完成的下一行插入：

   import subprocess, sys, json
   result = subprocess.run(
       [sys.executable, "scripts/tool_call_action_applier.py", "--source", str(api_response_path)],
       capture_output=True, text=True
   )

3. 紧接着读取执行结果：

   report_path = Path("runtime/action_apply/ACTION_APPLY_RESULT.json")
   if report_path.exists():
       report = json.loads(report_path.read_text(encoding="utf-8"))
   else:
       report = {"error": "missing ACTION_APPLY_RESULT.json"}

4. 将结果写入当前任务结果（result.json 或等价）：

   必须新增字段：
   - action_applier_called: true
   - action_apply_detected_actions
   - action_apply_applied_actions
   - a
