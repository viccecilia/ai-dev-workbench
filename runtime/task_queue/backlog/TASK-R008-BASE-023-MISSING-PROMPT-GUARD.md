
# TASK-R008-BASE-023-MISSING-PROMPT-GUARD

Round: REAL_VALIDATION_ROUND_001

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-05-02T09:27:26

Prompt Summary:
TASK-R008-BASE-023-MISSING-PROMPT-GUARD

You are AI Dev Workbench Action Generator.

STRICT RULES:
- Output XML only
- No explanation
- No markdown
- No code fences
- No extra text
- Do not say done

Goal:
Patch execution_engine_switch.py to prevent crash when NEXT_PROMPT.md is missing.

Constraints:
- Only modify scripts/execution_engine_switch.py
- Do not modify other files
- Do not change architecture
- Minimal patch only
- Preserve existing behavior

Required behavior:
- When NEXT_PROMPT.md is missing:
  - Do NOT raise FileNotFoundError
  - Write execution_engine_result.json with:
    status = "blocked_missing_prompt"
    action_applied = false
  - Print a clear message
  - Exit gracefully

Patch instructions:

<write_to_file>
  <path>runtime/patches/TASK-R008-BASE-023-MISSING-PROMPT-GUARD.md</path>
  <content><![CDATA[
# PATCH: MISSING PROMPT GUARD

## Target
scripts/execution_engine_switch.py

## Problem
Current code crashes when NEXT_PROMPT.md is missing:

FileNotFoundError: run
