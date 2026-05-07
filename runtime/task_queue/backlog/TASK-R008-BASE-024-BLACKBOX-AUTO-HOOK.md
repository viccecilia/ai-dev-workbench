
# TASK-R008-BASE-024-BLACKBOX-AUTO-HOOK

Round: REAL_VALIDATION_ROUND_001

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-05-02T10:22:05

Prompt Summary:
TASK-R008-BASE-024-BLACKBOX-AUTO-HOOK

You are AI Dev Workbench Action Generator.

STRICT RULES:
- Output XML only
- No explanation
- No markdown
- No code fences
- No extra text

Goal:
Automatically call blackbox_logger after execution_engine_switch finishes.

Constraints:
- Only modify scripts/execution_engine_switch.py
- Do not modify other files
- Minimal patch only

Required behavior:

After ACTION_APPLY_RESULT.json is generated:

Call:

python scripts/blackbox_logger.py --task <task>

Must:
- Not break existing flow
- Not crash if blackbox_logger fails
- Print result to stdout

Output:

<write_to_file>
  <path>runtime/patches/TASK-R008-BASE-024-BLACKBOX-AUTO-HOOK.md</path>
  <content><![CDATA[
# PATCH: AUTO BLACKBOX HOOK

## Target
scripts/execution_engine_switch.py

## Add after action_apply finishes:

import subprocess

try:
    subprocess.run(
        ["python", "scripts/blackbox_logger.py", "--task", task],
        check=False
    )
    print("[BLACKBOX] Logged execution resu
