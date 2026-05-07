<write_to_file>
  <path>runtime/patches/TASK-R008-BASE-020-FIX-TASK-ID-PARSER.md</path>
  <content><![CDATA[
# TASK-R008-BASE-020 FIX TASK ID PARSER

## 问题

Workbench 控制台自动识别 task 时，把：

TASK-R008-BASE-019-AUTOFILL-ROUND-TASK-OVERWRITE

错误识别为：

ASK-R008-BASE-019

## 正确规则

必须完整识别：

TASK-R008-BASE-019-AUTOFILL-ROUND-TASK-OVERWRITE

不能识别成：

ASK-R008-BASE-019
TASK-R008-BASE-019
R008-BASE-019

## 推荐函数

def parse_round_task(text: str):
    import re

    current_task_section = text.split("# CURRENT TASK")[-1] if "# CURRENT TASK" in text else text

    task_match = re.search(
        r"\b(TASK-R\d{3}(?:-[A-Z0-9]+)+)\b",
        current_task_section
    )

    task = task_match.group(1) if task_match else ""

    round_match = re.search(r"\bR\d{3}\b", task or current_task_section)
    round_id = round_match.group(0) if round_match else ""

    return {
        "round": round_id,
        "task": task,
    }

## 验收

输入：

# CURRENT TASK

TASK-R008-BASE-020-FIX-TASK-ID-PARSER

输出：

round = R008
task = TASK-R008-BASE-020-FIX-TASK-ID-PARSER
]]></content>
</write_to_file>