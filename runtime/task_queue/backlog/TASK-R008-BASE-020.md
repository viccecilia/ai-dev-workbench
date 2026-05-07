
# TASK-R008-BASE-020

Round: 

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-05-01T13:45:37

Prompt Summary:
TASK-R008-BASE-021-APPLY-TASK-PARSER-TO-UI

You are AI Dev Workbench Action Generator.

STRICT RULES:
- Output XML only
- No explanation
- No markdown
- No code fences
- No extra text

Goal:
Apply TASK ID parser fix into Workbench UI.

Constraints:
- Only modify ui/workbench_control_room.py
- Do not touch execution_engine
- Do not touch runner
- Do not touch applier
- Minimal patch only
- Avoid Streamlit session_state mutation error

Required behavior:
- Correctly parse full TASK ID
- Extract round (Rxxx)
- Auto-fill only when empty
- Provide overwrite button when already filled

Output:

<write_to_file>
  <path>runtime/patches/TASK-R008-BASE-021-APPLY-TASK-PARSER-TO-UI.md</path>
  <content><![CDATA[
# APPLY TASK PARSER TO UI

## Target File
ui/workbench_control_room.py

## Patch Plan

### 1. Add parser function

def parse_round_task(text: str):
    import re
    current_task_section = text.split("# CURRENT TASK")[-1] if "# CURRENT TASK" in text else text
    task_match = re.search(r"\
