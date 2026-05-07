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
    print("[BLACKBOX] Logged execution result")
except Exception as e:
    print(f"[BLACKBOX ERROR] {e}")

## Expected Behavior

Before:
→ manual logging

After:
→ automatic blackbox logging every run
]]></content>
</write_to_file>