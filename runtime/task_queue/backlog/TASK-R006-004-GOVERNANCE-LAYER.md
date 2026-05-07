
# TASK-R006-004-GOVERNANCE-LAYER

Round: R006 Governance Layer

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-04-28T20:10:51

Prompt Summary:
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

Short-term patch ru
