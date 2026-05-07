
# TASK-R008-BASE-015-API-RESPONSE-FINAL-ACTION-FIX

Round: TASK-R008

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-05-01T10:11:16

Prompt Summary:
TASK-R008-BASE-015-API-RESPONSE-FINAL-ACTION-FIX

目标：
修复 Workbench 的 execution_engine_switch 写入逻辑。

问题：
当前 API_RESPONSE.md 保存的是中间 action：
<read_file>...</read_file>

但 Workbench 最终反馈里已经出现了：
<write_to_file>...</write_to_file>

要求：
1. API_RESPONSE.md 必须保存最终 AI 输出的可执行 XML Action
2. 不能保存中间 read_file 指令
3. 如果最终输出没有 <write_to_file>，execution_engine_result.json 必须标记 failed
4. applied_actions=0 时，不允许标记任务完成
5. 不修改 runner
6. 不修改架构

验收：
运行 test123 任务后，API_RESPONSE.md 中必须是：

<write_to_file>
  <path>scripts/test123.py</path>
  <content><![CDATA[
print("test123 from strict xml task")
]]></content>
</write_to_file>

然后自动生成：
scripts/test123.py
