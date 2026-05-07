
# SYSTEM CONTEXT


# ROUND_BOOTSTRAP

Generated At:
2026-04-28T18:03:29.961553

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

# TASK-R006-004-GOVERNANCE-LAYER

## Round

R006 Governance Layer

---

## Goal

Create governance layer for Workbench.

Current system already has:

- execution layer
- memory layer
- queue layer

But lacks governance.

This causes:

- repo over scanning
- architecture hallucination
- scope explosion
- wrong file modifications

We need permanent rule control.

---

## Create Folder

runtime/governance/

---

## Required Files

### PERMANENT_RULES.md

Global permanent rules.

Examples:

- do not scan full repo unless explicitly required
- do not rewrite unrelated modules
- prefer local patch
- preserve working systems
- minimize blast radius

---

### BLUEPRINT_RULES.md

Current phase restrictions.

Examples:

Current phase:
R006

Focus:
queue
governance
automation

Avoid:
UI redesign
new execution engines
product expansion

---

### ROUND_RULES.md

Current round restrictions.

Example:

ONLY build governance layer

Do not modify queue logic

---

### TEMP_RULES.md

Short-term patch rules.

Example:

single file patch only
no architecture redesign

---

## Required Script

Create:

scripts/governance_builder.py

This script should:

- create governance folder
- generate rule files
- rebuild them safely
- print generated paths

Run via:

python -m scripts.governance_builder

---

## Constraints

Do not modify:

- autonomous_queue_engine.py
- context_brain_builder.py
- execution_engine_switch.py
- workbench_control_room.py

Do not scan full repo

Do not redesign architecture

---

## Success Criteria

Running:

python -m scripts.governance_builder

should generate:

runtime/governance/

with all rule files.
