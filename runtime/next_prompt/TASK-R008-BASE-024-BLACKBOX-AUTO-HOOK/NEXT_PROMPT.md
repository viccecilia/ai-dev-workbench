# GOVERNANCE RULES

# PERMANENT_RULES

- Do not scan full repo unless explicitly required.
- Do not rewrite unrelated modules.
- Prefer local patch over architecture rewrite.
- Preserve working systems.
- Minimize blast radius.
- Do not modify database unless explicitly required.
- Do not modify UI unless explicitly required.


# BLUEPRINT_RULES

Current Phase: R006

Focus:
- Queue
- Governance
- Automation

Avoid:
- UI redesign
- New execution engines
- Product expansion
- Architecture rewrite


# ROUND_RULES

Current Round: R006 Governance Layer

Allowed:
- Build governance files
- Inject governance into prompts

Forbidden:
- Modify queue engine
- Modify execution engine
- Modify context brain
- Scan full repo


# TEMP_RULES

Active Patch:
R006-005 Governance Injection

Rules:
- Only patch prompt injection.
- Do not create new architecture.
- Do not touch unrelated files.

----------------------------

# SYSTEM CONTEXT


# ROUND_BOOTSTRAP

Generated At:
2026-04-28T20:54:34.822471

---

## Current Phase
R005 Context Brain

---

## Current Blueprint
See CURRENT_BLUEPRINT.md

---

## Known Capabilities
- Execution engine routing
- Result artifact ingestion
- Code review pipeline
- Visual review pipeline
- Prompt generation
- Task isolation
- Artifact isolation

## Recent Failures
- Retry Exists: retry_plan.json
- Retry Exists: RETRY_PLAN.md
- Do not modify Streamlit session_state after widget creation
- Do not allow task routing drift
- Do not create hallucinated UI rewrites
- Do not pollute prompt context

## Last Round Summary
No previous round summary found.

---

## Recommended Next Task
TASK-R005-002-CONTEXT-BRAIN-TAB

---

## Guardrails
- Do not hallucinate React UI
- Do not rewrite unrelated modules
- Do not break routing
- Do not mutate session state incorrectly


----------------------------

# CURRENT TASK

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
