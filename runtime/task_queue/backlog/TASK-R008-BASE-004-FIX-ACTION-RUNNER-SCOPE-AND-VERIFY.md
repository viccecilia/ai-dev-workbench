
# TASK-R008-BASE-004-FIX-ACTION-RUNNER-SCOPE-AND-VERIFY

Round: TASK-R008

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-04-30T14:45:46

Prompt Summary:
TASK-R008-BASE-004-FIX-ACTION-RUNNER-SCOPE-AND-VERIFY

目标：
修复 local_action_runner 写入白名单和 applier 假阳性问题。

必须修改：
- scripts/local_action_runner.py
- scripts/tool_call_action_applier.py

1. local_action_runner.py：
在 ALLOWED_EXACT 中新增允许写入：
- scripts/tool_call_action_applier.py
- scripts/test_tool_call_action_applier.py
- scripts/test_local_action_runner_write.py

禁止：
- 开放整个 scripts/
- 放开敏感路径限制

2. tool_call_action_applier.py：
每次调用 local_action_runner 写文件后，必须验证：
- 目标文件真实存在
- 文件内容非空

如果不存在：
- failed_actions +1
- 不加入 written_files

3. 重新测试：
python scripts\local_action_runner.py write_file scripts/test_local_action_runner_write.py TEST_WRITE_TO_SCRIPTS
type scripts\test_local_action_runner_write.py

4. 再跑：
python scripts\test_tool_call_action_applier.py

验收：
- scripts/test_local_action_runner_write.py 能被写入
- applier 不再假阳性
