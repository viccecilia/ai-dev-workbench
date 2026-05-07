
# TASK-R008-BASE-002-TOOL-CALL-ACTION-APPLIER

Round: TASK-R008

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-04-30T12:31:21

Prompt Summary:
TASK-R008-BASE-002-TOOL-CALL-ACTION-APPLIER

目标：
让 Workbench 能解析 API_RESPONSE.md / raw_api_response.json 中的工具动作标签，并真实执行本地动作。

必须修改：
- scripts/local_action_runner.py
- scripts/codex_execution_artifact_service.py
或当前负责保存 API_RESPONSE.md 的执行器文件

必须实现：
1. 识别以下标签：
- <write_to_file><path>...</path><content>...</content></write_to_file>
- <execute_command><command>...</command></execute_command>

2. 对 write_to_file：
真实写入 path 指定文件。

3. 对 execute_command：
真实执行 command，并保存 stdout/stderr。

4. 每次应用动作后，生成：
runtime/action_apply/ACTION_APPLY_RESULT.json

包含：
- detected_actions
- applied_actions
- failed_actions
- written_files
- executed_commands

5. 禁止：
- 只保存 API_RESPONSE.md
- 只输出“完成”
- 不解析动作标签

验收：
给一个测试 API_RESPONSE.md，里面包含：
<write_to_file>
<path>runtime/artifacts/tool_call_probe.txt</path>
<content>TOOL_CALL_WRITE_OK</content>
</write_to_file>

运行 applier 后，必须真实生成：
runtime/artifacts/tool_call_probe.txt

内容：
TOOL_CALL_WRITE_OK
