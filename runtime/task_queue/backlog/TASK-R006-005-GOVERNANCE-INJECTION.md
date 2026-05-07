
# TASK-R006-005-GOVERNANCE-INJECTION

Round: R006 Governance Layer

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-04-28T20:16:09

Prompt Summary:
# TASK-R006-005-GOVERNANCE-INJECTION

## Round

R006 Governance Layer

---

## Goal

Inject governance rules into task prompts.

Current system already has:

- Context Brain injection
- Queue Engine
- Governance rule files

But governance files currently only exist as documents.

They are not yet injected into execution prompts.

---

## Required Prompt Order

Final execution prompt must be:

PERMANENT_RULES
→ BLUEPRINT_RULES
→ ROUND_RULES
→ TEMP_RULES
→ ROUND_BOOTSTRAP
→ CURRENT_TASK

---

## ONLY MODIFY

ui/workbench_control_room.py

---

## Allowed Changes

- add a helper function to read governance files
- update existing prompt injection function
- preserve current Context Brain injection
- keep save / execute flow unchanged

---

## Governance Files

Read from:

runtime/governance/PERMANENT_RULES.md
runtime/governance/BLUEPRINT_RULES.md
runtime/governance/ROUND_RULES.md
runtime/governance/TEMP_RULES.md

If a file does not exist, skip it safely.

---

## Existing Behavior To Prese
