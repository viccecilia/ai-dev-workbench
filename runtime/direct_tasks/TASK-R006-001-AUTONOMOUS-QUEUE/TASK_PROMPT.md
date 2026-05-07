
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

# TASK-R006-001-AUTONOMOUS-QUEUE

## Round

R006 Autonomous Queue

## Goal

Build the first version of:

scripts/autonomous_queue_engine.py

This script should create the first autonomous scheduling layer for Workbench.

---

## Problem

Current system can:

- generate prompts
- execute tasks
- review outputs
- store memory via context brain

But it still requires human decision making for:

- what task to do next
- task ordering
- retry prioritization
- blocked task handling

We need the first autonomous queue layer.

---

## Create Queue Structure

runtime/task_queue/

with subfolders:

- backlog/
- ready/
- running/
- blocked/
- completed/

Create missing folders automatically.

---

## Script Responsibilities

autonomous_queue_engine.py should:

### 1. scan queue folders

Detect all tasks in:

- backlog
- ready
- running
- blocked
- completed

---

### 2. score backlog tasks

Priority score factors:

- architecture importance
- dependency readiness
- retry urgency
- business impact

Simple scoring is enough for v1.

---

### 3. recommend next task

Output:

runtime/task_queue/NEXT_TASK_RECOMMENDATION.md

Include:

- highest priority task
- why it was selected
- recommended execution engine
- blocked dependencies if any

---

### 4. read Context Brain

Must read:

runtime/context_brain/ROUND_BOOTSTRAP.md

to avoid selecting bad tasks.

---

## Constraints

- Do not modify UI
- Do not modify database
- Do not rewrite execution engine
- Keep implementation lightweight
- Must safely handle empty folders
- Must run with:

python -m scripts.autonomous_queue_engine

---

## Output

Print:

- queue summary
- next recommended task
- generated files

Return non-zero only on real failure.
