# SYSTEM_CAPABILITY_MAP

Round: `R001`
Generated: `2026-04-27T10:59:40`

---

# Summary

R001-5 adds a capability review layer so Workbench can understand what abilities were gained, classify them into trunk/branch/leaf, and recommend the next round.

---

## Trunk Capabilities

### architecture

- Source: `skill_registry`
- Description: Core capability domain: architecture
- Evidence: `memory/skills/index/skill_registry.json`
- Next action: Keep as capability trunk; expand only through reviewed branch/leaf skills.

### context

- Source: `skill_registry`
- Description: Core capability domain: context
- Evidence: `memory/skills/index/skill_registry.json`
- Next action: Keep as capability trunk; expand only through reviewed branch/leaf skills.

### debugging

- Source: `skill_registry`
- Description: Core capability domain: debugging
- Evidence: `memory/skills/index/skill_registry.json`
- Next action: Keep as capability trunk; expand only through reviewed branch/leaf skills.

### execution

- Source: `skill_registry`
- Description: Core capability domain: execution
- Evidence: `memory/skills/index/skill_registry.json`
- Next action: Keep as capability trunk; expand only through reviewed branch/leaf skills.

### memory

- Source: `skill_registry`
- Description: Core capability domain: memory
- Evidence: `memory/skills/index/skill_registry.json`
- Next action: Keep as capability trunk; expand only through reviewed branch/leaf skills.

### planning

- Source: `skill_registry`
- Description: Core capability domain: planning
- Evidence: `memory/skills/index/skill_registry.json`
- Next action: Keep as capability trunk; expand only through reviewed branch/leaf skills.

### review

- Source: `skill_registry`
- Description: Core capability domain: review
- Evidence: `memory/skills/index/skill_registry.json`
- Next action: Keep as capability trunk; expand only through reviewed branch/leaf skills.

### verification

- Source: `skill_registry`
- Description: Core capability domain: verification
- Evidence: `memory/skills/index/skill_registry.json`
- Next action: Keep as capability trunk; expand only through reviewed branch/leaf skills.


---

## Branch Capabilities

### runtime/skill_selection_and_context_injection

- Source: `runtime`
- Description: Runtime can select relevant skills for a task and inject them into Codex context.
- Evidence: `runtime\selected_skills\selected_skills.json`
- Next action: Measure whether selected skills improved execution quality and record deviations.

### verification/result_feedback_loop

- Source: `verification`
- Description: Execution results can be collected from result.json and used as review evidence.
- Evidence: `worktrees\task-wb-r0-001\result.json`, `worktrees\task-wb-r0-002\result.json`, `worktrees\task-wb-r0-003\result.json`, `worktrees\task-wb-r0-004\result.json`, `worktrees\task-wb-r0-005\result.json`, `worktrees\task-wb-r0-006\result.json`, `worktrees\task-wb-r0-007\result.json`, `worktrees\task-wb-r0-008\result.json`
- Next action: Use result.json as input to capability review and next-round planning.


---

## Leaf Capabilities

### execution/safe_patch

- Source: `skill_registry`
- Description: Operational skill: execution/safe_patch
- Evidence: `memory/skills/index/skill_registry.json`
- Next action: Use as selectable/injectable execution capability; review after real task usage.

### execution/minimal_patch

- Source: `skill_registry`
- Description: Operational skill: execution/minimal_patch
- Evidence: `memory/skills/index/skill_registry.json`
- Next action: Use as selectable/injectable execution capability; review after real task usage.

### review/code_review

- Source: `skill_registry`
- Description: Operational skill: review/code_review
- Evidence: `memory/skills/index/skill_registry.json`
- Next action: Use as selectable/injectable execution capability; review after real task usage.

### memory/lesson_memory

- Source: `skill_registry`
- Description: Operational skill: memory/lesson_memory
- Evidence: `memory/skills/index/skill_registry.json`
- Next action: Use as selectable/injectable execution capability; review after real task usage.

### context/context_pack

- Source: `skill_registry`
- Description: Operational skill: context/context_pack
- Evidence: `memory/skills/index/skill_registry.json`
- Next action: Use as selectable/injectable execution capability; review after real task usage.

### context/retrieval

- Source: `skill_registry`
- Description: Operational skill: context/retrieval
- Evidence: `memory/skills/index/skill_registry.json`
- Next action: Use as selectable/injectable execution capability; review after real task usage.

### architecture/system_design

- Source: `skill_registry`
- Description: Operational skill: architecture/system_design
- Evidence: `memory/skills/index/skill_registry.json`
- Next action: Use as selectable/injectable execution capability; review after real task usage.

### debugging/traceback_repair

- Source: `skill_registry`
- Description: Operational skill: debugging/traceback_repair
- Evidence: `memory/skills/index/skill_registry.json`
- Next action: Use as selectable/injectable execution capability; review after real task usage.

### planning/task_decomposition

- Source: `skill_registry`
- Description: Operational skill: planning/task_decomposition
- Evidence: `memory/skills/index/skill_registry.json`
- Next action: Use as selectable/injectable execution capability; review after real task usage.

### verification/test_feedback_loop

- Source: `skill_registry`
- Description: Operational skill: verification/test_feedback_loop
- Evidence: `memory/skills/index/skill_registry.json`
- Next action: Use as selectable/injectable execution capability; review after real task usage.


---

# Operating Rule

Capability Review 不替代 Verification。

Verification 判断：

```text
是否成功
```

Capability Review 判断：

```text
成功之后，系统能力增加了什么
```
