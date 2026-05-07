
# TASK-R008-BASE-013-ALLOW-SCRIPTS-SCOPE-test123

Round: TASK-R008

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-05-01T09:58:15

Prompt Summary:
TASK-R008-BASE-013-ALLOW-SCRIPTS-SCOPE

目标：
修复 local_action_runner.py 的安全写入范围，使 AI Dev Workbench 可以通过 XML Action 在 scripts/ 目录下创建测试 py 文件。

背景：
当前 applier 已经能识别 XML：
detected_actions = 1

但 runner 返回：
path is not in allowed scope

说明：
AI → API_RESPONSE.md → applier 已经通了。
断点在 local_action_runner.py 的 allowed scope。

要求：
1. 只修改 scripts/local_action_runner.py
2. 不修改 execution_engine
3. 不修改 tool_call_action_applier.py
4. 不引入新架构
5. 在允许写入范围中加入 scripts/
6. 保留原有 runtime/ 等安全范围
7. 修改后必须支持以下 action：

<write_to_file>
  <path>scripts/test123.py</path>
  <content><![CDATA[
print("test123 from workbench task")
]]></content>
</write_to_file>

验收标准：
1. 运行：

python scripts/tool_call_action_applier.py --source runtime/execution_engine/TASK-R008-BASE-test123/API_RESPONSE.md

2. 必须生成：

scripts/test123.py

3. ACTION_APPLY_RESULT.json 中必须显示：

detected_actions = 1
applied_actions = 1
failed_actions = 0

4. scripts/test123.py 内容必须包含：

print("test123 from workbench task")

输出要求：
只能输出 XML Action。
禁止解释。
禁止 Markd
