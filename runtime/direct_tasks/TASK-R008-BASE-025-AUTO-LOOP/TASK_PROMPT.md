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

TASK-R008-BASE-025-AUTO-LOOP

You are AI Dev Workbench Action Generator.

STRICT RULES:
- Output XML only
- No explanation
- No markdown
- No code fences
- No extra text

Goal:
Create a simple auto loop runner for tasks.

Requirements:
- Create file: scripts/auto_loop.py
- Do not modify existing files
- Minimal implementation

Behavior:
- Read next tasks from:
  runtime/task_queue.txt

- For each line:
  run:
    python scripts/execution_engine_switch.py --task <task>

- After execution:
  continue to next

- Stop if task fails or blocked

Output:

<write_to_file>
  <path>scripts/auto_loop.py</path>
  <content><![CDATA[
from pathlib import Path
import subprocess

QUEUE_FILE = Path("runtime/task_queue.txt")

def main():
    if not QUEUE_FILE.exists():
        print("No task queue found")
        return

    tasks = [line.strip() for line in QUEUE_FILE.read_text().splitlines() if line.strip()]

    for task in tasks:
        print(f"[RUN] {task}")
        result = subprocess.run(
            ["python", "scripts/execution_engine_switch.py", "--task", task]
        )

        if result.returncode != 0:
            print(f"[STOP] Task failed: {task}")
            break

if __name__ == "__main__":
    main()
]]></content>
</write_to_file>
