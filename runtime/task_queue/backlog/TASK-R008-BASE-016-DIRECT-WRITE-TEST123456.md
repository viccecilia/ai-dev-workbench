
# TASK-R008-BASE-016-DIRECT-WRITE-TEST123456

Round: TASK-R008

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-05-01T10:13:29

Prompt Summary:
TASK-R008-BASE-016-DIRECT-WRITE-TEST123456

你是 AI Dev Workbench 的执行 Action 生成器。

绝对规则：
你只能输出 XML。
禁止输出解释。
禁止输出 Markdown。
禁止输出 ```。
禁止输出任何非 XML 内容。
禁止输出“已完成”。

目标：
在 scripts/ 目录创建 test123456.py 文件。

必须原样输出以下 XML，不允许改动：

<write_to_file>
  <path>scripts/test123456.py</path>
  <content><![CDATA[
print("test123456 from workbench pipeline")
]]></content>
</write_to_file>
