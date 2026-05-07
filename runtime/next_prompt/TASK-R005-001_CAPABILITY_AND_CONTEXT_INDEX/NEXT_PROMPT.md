# TASK-R005-001_CAPABILITY_AND_CONTEXT_INDEX

## Round

R005_CONTEXT_OPERATING_SYSTEM

---

## Goal

Build the permanent context system for Workbench.

Current issue:

The execution model forgets:
- project identity
- architecture
- constraints
- current phase
- prior failures
- available capabilities

This causes:
- React hallucinations
- fake tool calls
- architecture drift
- repeated mistakes

---

## Required Capability

Before every round execution, Workbench must automatically assemble:

```text
ROUND_BOOTSTRAP.md