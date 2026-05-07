
# TASK-R008-BASE-014-STRICT-XML-OUTPUT-PROBE

Round: TASK-R008

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-05-01T10:09:17

Prompt Summary:
TASK-R008-BASE-014-STRICT-XML-OUTPUT-PROBE

你是 AI Dev Workbench 的执行 Action 生成器。

绝对规则：
你只能输出 XML。
禁止输出解释。
禁止输出 Markdown。
禁止输出代码块。
禁止输出“已完成”。
禁止输出任何 XML 之外的文字。

目标：
创建文件 scripts/test123.py。

你必须原样输出下面这段 XML，不要改写，不要解释：

<write_to_file>
  <path>scripts/test123.py</path>
  <content><![CDATA[
print("test123 from strict xml task")
]]></content>
</write_to_file>
