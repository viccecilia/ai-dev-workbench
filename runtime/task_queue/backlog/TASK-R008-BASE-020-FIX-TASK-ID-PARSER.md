
# TASK-R008-BASE-020-FIX-TASK-ID-PARSER

Round: 

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-05-01T13:21:11

Prompt Summary:
TASK-R008-BASE-020-FIX-TASK-ID-PARSER

你是 AI Dev Workbench 的执行 Action 生成器。

绝对规则：
你只能输出 XML。
禁止解释。
禁止 Markdown。
禁止代码块。
禁止任何非 XML 内容。
禁止“已完成”。

目标：
生成任务 ID 识别规则修复说明文件，修复 Workbench 控制台把 TASK-R008-BASE-019 错识别为 ASK-R008-BASE-019 的问题。

必须输出：

<write_to_file>
  <path>runtime/patches/TASK-R008-BASE-020-FIX-TASK-ID-PARSER.md</path>
  <content><![CDATA[
# TASK-R008-BASE-020 FIX TASK ID PARSER

## 问题

Workbench 控制台自动识别 task 时，把：

TASK-R008-BASE-019-AUTOFILL-ROUND-TASK-OVERWRITE

错误识别为：

ASK-R008-BASE-019

说明当前 task 识别逻辑没有强制从 TASK- 开始匹配，或者对字符串做了错误截断。

---

## 正确识别规则

必须识别完整 TASK ID：

TASK-R008-BASE-019-AUTOFILL-ROUND-TASK-OVERWRITE

不能识别成：

ASK-R008-BASE-019
TASK-R008-BASE-019
R008-BASE-019

---

## 推荐函数

```python
def parse_round_task(text: str):
    import re

    task_match = re.search(
        r"\b(TASK-R\d{3}(?:-[A-Z0-9]+)+)\b",
        text
    )

    task = task_match.group(1) if task_match else ""

    round_match = re.search(r"\bR\d{3}\b", task or text)
    round_id = round_match.group(
