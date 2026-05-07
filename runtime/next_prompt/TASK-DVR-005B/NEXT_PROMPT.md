# TASK-R0032-HOTFIX-001

## Goal

Fix two critical Workbench issues before continuing R003-2.

---

## Issue 1

OpenAI API currently fails:

Unsupported value: temperature

Remove unsupported temperature config or fallback to model default.

Modify:

scripts/execution_engine_switch.py

---

## Issue 2

Artifact Viewer currently mixes historical task outputs with current execution outputs.

It should isolate artifacts by:

round_id
task_id

Modify:

ui/workbench_control_room.py

---

## Required Behavior

When a new round starts:

runtime/rounds/{round_id}/

When a new task runs:

runtime/rounds/{round_id}/tasks/{task_id}/

Artifact Viewer should only display current round artifacts.

---

## Do not touch:

DaDa
backend
database
auth
business logic

---

## Success Criteria

1. OpenAI API executes successfully
2. Artifact Viewer only shows current round outputs
3. Old TASK-DVR outputs no longer pollute new round execution