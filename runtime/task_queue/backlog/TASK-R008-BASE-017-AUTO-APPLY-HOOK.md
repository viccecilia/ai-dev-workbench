
# TASK-R008-BASE-017-AUTO-APPLY-HOOK

Round: TASK-R008

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-05-01T10:15:45

Prompt Summary:
TASK-R008-BASE-017-AUTO-APPLY-HOOK

目标：
让 Workbench 在生成 API_RESPONSE.md 后自动执行 tool_call_action_applier。

问题：
当前必须手动执行 applier，说明 execution_engine_switch 没有触发执行层。

要求：
1. 修改 scripts/execution_engine_switch.py
2. 在写入 API_RESPONSE.md 后，自动执行：

python scripts/tool_call_action_applier.py --source <API_RESPONSE.md路径>

3. 捕获执行结果
4. 将结果写入 execution_engine_result.json
5. 如果 applied_actions = 0，必须标记任务失败
6. 不修改 runner
7. 不修改 applier
8. 不引入新架构

验收标准：
运行 TASK-R008-BASE-016-DIRECT-WRITE-TEST123456 时：

无需手动执行 applier

自动生成：
scripts/test123456.py

并且 execution_engine_result.json 显示：

applied_actions = 1
