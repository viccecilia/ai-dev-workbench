
# TASK-R008-BASE-007-AUTONOMOUS-ACTION-LOOP

Round: TASK-R008

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-04-30T17:03:59

Prompt Summary:
TASK-R008-BASE-007-AUTONOMOUS-ACTION-LOOP

目标：
让 Workbench 不再只输出代码，而是自动执行本地动作。

必须实现：

1. 当 LLM 输出中包含需要写文件的内容时：
   自动转换为 local_action_runner 调用。

2. 必须支持最小动作：
   write_file

3. 流程必须是：

AI_RESPONSE
→ parse action
→ call scripts/local_action_runner.py write_file <path> <content>
→ verify file exists
→ verify content
→ write ACTION_APPLY_RESULT.json

4. 测试任务：

创建：
runtime/test_creation/test_file.py
runtime/test_creation/test_file.json
runtime/test_creation/test_file.md

内容分别：
OK
{"status": "OK"}
OK

5. 成功后必须真实存在这些文件。

禁止：
- 只输出代码
- 只输出计划
- 不调用 local_action_runner
- 没有本地验证就说完成

验收：
执行后本地运行：

type runtime\test_creation\test_file.py
type runtime\test_creation\test_file.json
type runtime\test_creation\test_file.md

必须分别输出：
OK
{"status": "OK"}
OK
