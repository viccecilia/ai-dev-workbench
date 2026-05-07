
# TASK-R006-006-STRATEGIC-VALIDATOR

Round: R006 Strategic Validation

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-04-28T20:44:24

Prompt Summary:
# TASK-R006-006-STRATEGIC-VALIDATOR

## Round

R006 Strategic Validation

---

## Goal

Create a pre-execution strategic validator.

Current system already has:

- Execution Layer
- Context Brain
- Queue Engine
- Governance Rules
- Governance Injection

But there is still one risk:

The strategist instruction itself may be wrong.

Examples:

- wrong file path
- wrong source mapping
- wrong entrypoint
- too large scope
- conflict with governance rules

We need a validator before execution.

---

## Create File

scripts/pre_execution_validator.py

---

## Required Behavior

The validator should check a task prompt before execution.

It should validate:

1. Required files exist
2. Allowed files are clear
3. Forbidden files are not mentioned as modification targets
4. Governance rules exist
5. Context Brain exists
6. Scope is not too broad
7. No full repo scan unless explicitly allowed

---

## Inputs

Read:

runtime/governance/PERMANENT_RULES.md
runtime/governance/BLUEPRINT_RULES.md
runti
