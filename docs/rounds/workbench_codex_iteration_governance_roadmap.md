# Workbench x Codex Iteration Governance Roadmap

Date: 2026-05-04

## 1. Target

This roadmap defines the rounds required to upgrade Workbench from a task/file management system into a governance workbench that can drive Codex through iterative software delivery.

Target operating model:

```text
Codex executes.
Workbench governs.
Human decides.
```

Workbench should eventually be able to:

- register local Round / Task packages
- validate whether Codex is allowed to start
- inject the right context into Codex before each round
- observe what Codex actually changed
- verify whether Codex completed the work correctly
- decide whether the next round can start
- preserve lessons, results, failures, and next-round context

## 2. Current Problems To Solve

### Problem 1: Codex can drift when given too many tasks

If many rounds are given at once, Codex may skip tasks, run insufficient verification, or start implementing later-round work too early.

Required Workbench capability:

```text
Round boundary control
Task order control
Stop-on-failure behavior
```

### Problem 2: Codex can claim completion without independent evidence

Codex can write code and say tests passed, but Workbench needs persistent evidence.

Required Workbench capability:

```text
Verification authority
Acceptance evidence storage
Result import
```

### Problem 3: Codex should not approve its own next round

The executor should not be the final gatekeeper.

Required Workbench capability:

```text
Round gate
Next allowed action
Human/Workbench release decision
```

### Problem 4: Workbench must know what Codex actually did

Codex reports are useful, but Workbench must inspect real file changes and generated artifacts.

Required Workbench capability:

```text
Observer / flight recorder
File change scan
Rollback manifest
Action timeline
```

### Problem 5: Next-round context must be generated from real state

The next Codex prompt should be based on queue state, previous result, verification result, observer findings, goal state, and remaining tasks.

Required Workbench capability:

```text
Context injection authority
Codex task brief generation
Execution boundary generation
```

## 3. Recommended Build Strategy

Do not build the whole system in one pass.

Recommended execution rhythm:

```text
1 small module = 1 round
1 round = build task + test task + collaboration acceptance task
```

Each round should produce:

- changed file list
- task status
- verification result
- acceptance result
- round result report
- next-round recommendation

## 4. Round Roadmap

## ROUND-GOV-001: Local Round Package Standard

### Goal

Make Workbench able to recognize, load, and validate local round packages.

### Module Unit

```text
Round Package Registry
```

### Expected Directory Shape

```text
workbench_execution_queue/
  queue.json
  ROUND-GOV-001-local-round-package-standard/
    ROUND_GOAL.md
    TASK_LIST.md
    ALLOWED_SCOPE.md
    FORBIDDEN_SCOPE.md
    VERIFICATION_PLAN.md
    ACCEPTANCE_CRITERIA.md
    STATUS.json
```

### Tasks

#### TASK-GOV-001-001: Define Round Package Schema

Type: execution

Implement or document the required files for a valid round package:

- `ROUND_GOAL.md`
- `TASK_LIST.md`
- `ALLOWED_SCOPE.md`
- `FORBIDDEN_SCOPE.md`
- `VERIFICATION_PLAN.md`
- `ACCEPTANCE_CRITERIA.md`
- `STATUS.json`

Completion evidence:

- schema documentation exists
- sample round package exists
- package includes execution, testing, and acceptance tasks

#### TASK-GOV-001-002: Implement Round Package Loader

Type: execution

Create or update a service that can read `queue.json`, find `ready` rounds, and load their package files.

Expected output:

```text
runtime/iteration_loop/CURRENT_ROUND.json
```

Completion evidence:

- loader can read a valid round package
- loader reports missing files
- loader does not crash on empty queue

#### TASK-GOV-001-003: Test Round Package Loader

Type: test

Test scenarios:

- valid package
- missing `VERIFICATION_PLAN.md`
- blocked round
- completed round
- empty queue

Completion evidence:

- test output recorded
- failed package is rejected
- ready package is loaded

#### TASK-GOV-001-004: Acceptance - Package Registry Works With Queue

Type: collaboration acceptance

Validate that Workbench can move from `queue.json` to one specific round package without relying on chat context.

Acceptance criteria:

- Workbench can identify the next ready round
- Workbench can load all required package files
- Workbench can reject invalid packages
- Workbench can write a clear status report

Small module completion:

```text
Round Package Registry is complete.
Workbench can now understand local round packages.
```

## ROUND-GOV-002: Pre-Execution Validator

### Goal

Prevent Codex from starting invalid, unsafe, oversized, or poorly specified rounds.

### Module Unit

```text
Pre-Execution Gate
```

### Tasks

#### TASK-GOV-002-001: Implement Validation Rules

Type: execution

Validator must check:

- round has a clear goal
- task list exists
- allowed scope exists
- forbidden scope exists
- verification plan exists
- acceptance criteria exists
- dependencies are completed
- round is not too large
- round has at least one test task
- round has at least one collaboration acceptance task

Expected output:

```text
runtime/validation/PRE_EXECUTION_VALIDATION.md
runtime/validation/PRE_EXECUTION_VALIDATION.json
```

#### TASK-GOV-002-002: Enforce Allowed And Forbidden Scope

Type: execution

Add validation logic that parses scope files and generates an execution boundary.

Expected output:

```text
runtime/iteration_loop/EXECUTION_BOUNDARY.md
```

#### TASK-GOV-002-003: Test Pre-Execution Validator

Type: test

Test scenarios:

- valid round passes
- missing acceptance criteria blocks execution
- missing verification plan blocks execution
- dependency not completed blocks execution
- oversized task list warns or blocks

#### TASK-GOV-002-004: Acceptance - Validator Can Block Codex

Type: collaboration acceptance

Acceptance criteria:

- invalid round cannot be marked `running`
- valid round can proceed to context generation
- validation result is saved
- failure reason is understandable

Small module completion:

```text
Pre-Execution Gate is complete.
Workbench can now decide whether Codex may start.
```

## ROUND-GOV-003: Codex Context Injection

### Goal

Generate the exact context Codex should receive before executing the current round.

### Module Unit

```text
Codex Task Brief Generator
```

### Tasks

#### TASK-GOV-003-001: Generate Current Codex Task Brief

Type: execution

Generate:

```text
runtime/iteration_loop/CODEX_TASK_BRIEF.md
```

It must include:

- current round ID
- current round goal
- tasks to execute
- allowed scope
- forbidden scope
- required verification
- acceptance criteria
- required output files

#### TASK-GOV-003-002: Generate Context Injection From Previous State

Type: execution

Generate:

```text
runtime/iteration_loop/CODEX_CONTEXT_INJECTION.md
```

It should include:

- previous round summary if available
- previous verification result
- previous file changes
- current queue state
- current goal state if available
- unresolved risks

#### TASK-GOV-003-003: Test Context Generation

Type: test

Test scenarios:

- first round with no previous result
- second round with previous result
- previous round failed
- missing observer result
- missing verification result

#### TASK-GOV-003-004: Acceptance - Codex Receives Bounded Context

Type: collaboration acceptance

Acceptance criteria:

- generated brief is sufficient for Codex to execute the round
- brief does not include unrelated future-round tasks
- forbidden scope is visible
- verification requirements are visible
- output requirements are visible

Small module completion:

```text
Codex Task Brief Generator is complete.
Workbench can now tell Codex what to do next.
```

## ROUND-GOV-004: Codex Result Importer

### Goal

Make Workbench able to import and normalize Codex result packages after a round finishes.

### Module Unit

```text
Codex Result Importer
```

### Expected Codex Output

```text
runtime/results/{round_id}/
  RESULT.json
  PATCH_SUMMARY.md
  CONCLUSION.md
  TEST_OUTPUT.md
```

### Tasks

#### TASK-GOV-004-001: Define Codex Result Contract

Type: execution

Define required Codex result files:

- `RESULT.json`
- `PATCH_SUMMARY.md`
- `CONCLUSION.md`
- `TEST_OUTPUT.md`

`RESULT.json` should include:

- round_id
- task_status
- files_changed
- commands_run
- tests_run
- declared_completion
- known_risks

#### TASK-GOV-004-002: Implement Result Importer

Type: execution

Importer should read Codex result files and write:

```text
runtime/iteration_loop/LAST_CODEX_RESULT.json
runtime/iteration_loop/LAST_CODEX_RESULT_SUMMARY.md
```

#### TASK-GOV-004-003: Test Result Importer

Type: test

Test scenarios:

- complete result package
- missing `TEST_OUTPUT.md`
- malformed `RESULT.json`
- result round ID does not match current round

#### TASK-GOV-004-004: Acceptance - Workbench Knows What Codex Claimed

Type: collaboration acceptance

Acceptance criteria:

- Workbench can import Codex result
- Workbench can detect incomplete result packages
- Workbench can reject mismatched round ID
- Workbench can summarize Codex's declared work

Small module completion:

```text
Codex Result Importer is complete.
Workbench can now read what Codex says it did.
```

## ROUND-GOV-005: Observer / Flight Recorder

### Goal

Make Workbench inspect what Codex actually changed, independently of Codex's self-report.

### Module Unit

```text
Execution Observer
```

### Tasks

#### TASK-GOV-005-001: Create Pre-Execution Snapshot

Type: execution

Before Codex execution, record:

- target files
- file hashes
- timestamp
- round ID

Expected output:

```text
runtime/observer/snapshots/{round_id}/
```

#### TASK-GOV-005-002: Scan Post-Execution File Changes

Type: execution

After Codex execution, generate:

```text
runtime/observer/LATEST_FILE_CHANGES.json
```

It should include:

- added files
- modified files
- deleted files
- changed paths outside allowed scope
- touched forbidden paths

#### TASK-GOV-005-003: Generate Action Timeline

Type: execution

Generate:

```text
runtime/observer/ACTION_TIMELINE.md
```

Timeline should include:

- round selected
- validation result
- context generated
- Codex result imported
- verification run
- gate decision

#### TASK-GOV-005-004: Generate Rollback Manifest

Type: execution

Generate:

```text
runtime/observer/ROLLBACK_MANIFEST.json
```

It should list files needed to restore the pre-execution state.

#### TASK-GOV-005-005: Test Observer

Type: test

Test scenarios:

- no file changes
- one allowed file modified
- one forbidden file modified
- one new file created
- one file deleted

#### TASK-GOV-005-006: Acceptance - Actual Changes Are Audited

Type: collaboration acceptance

Acceptance criteria:

- observer detects actual changed files
- observer detects forbidden changes
- observer writes rollback manifest
- observer output can be used by the verification gate

Small module completion:

```text
Execution Observer is complete.
Workbench can now inspect what Codex actually did.
```

## ROUND-GOV-006: Compliance And Verification Gate

### Goal

Make Workbench judge whether Codex did the work correctly and safely.

### Module Unit

```text
Verification Authority
```

### Tasks

#### TASK-GOV-006-001: Implement Compliance Report

Type: execution

Generate:

```text
runtime/iteration_loop/EXECUTION_COMPLIANCE_REPORT.md
runtime/iteration_loop/EXECUTION_COMPLIANCE_REPORT.json
```

Check:

- task package was loaded
- pre-execution validation passed
- Codex result package exists
- required output files exist
- forbidden scope was not touched
- required tests were run
- acceptance tasks were not skipped

#### TASK-GOV-006-002: Implement Verification Result Aggregator

Type: execution

Generate:

```text
runtime/verification/VERIFICATION_RESULT.json
runtime/verification/VERIFICATION_RESULT.md
```

Aggregate:

- test output
- observer result
- Codex claimed result
- acceptance criteria
- missing evidence

#### TASK-GOV-006-003: Implement Acceptance Result

Type: execution

Generate:

```text
runtime/verification/ACCEPTANCE_RESULT.md
runtime/verification/ACCEPTANCE_RESULT.json
```

Acceptance should answer:

- did all execution tasks complete?
- did all test tasks pass?
- did collaboration acceptance pass?
- can this round be marked completed?

#### TASK-GOV-006-004: Test Verification Gate

Type: test

Test scenarios:

- all checks pass
- tests missing
- forbidden file touched
- acceptance criteria not met
- Codex declared complete but evidence missing

#### TASK-GOV-006-005: Acceptance - Workbench Can Override Codex Completion Claim

Type: collaboration acceptance

Acceptance criteria:

- Codex can claim complete but Workbench can block
- Workbench can explain why blocked
- Workbench can mark round completed only when evidence passes
- verification result is persisted

Small module completion:

```text
Verification Authority is complete.
Workbench can now judge whether Codex did well enough.
```

## ROUND-GOV-007: Goal State And Next Allowed Action

### Goal

Make Workbench know where it is in the task, round, module, and long-term platform goal.

### Module Unit

```text
Goal State Engine
```

### Tasks

#### TASK-GOV-007-001: Define Goal State Data

Type: execution

Goal state should include:

- long_term_goal
- module_goal
- round_goal
- current_task
- current_position
- task_goal_completed
- round_goal_completed
- module_goal_completed
- over_execution_detected
- under_execution_detected
- next_allowed_action

Expected output:

```text
runtime/goal_state/GOAL_STATE.json
```

#### TASK-GOV-007-002: Generate Position Report

Type: execution

Generate:

```text
runtime/goal_state/POSITION_REPORT.md
```

It should explain:

- what was just completed
- what remains incomplete
- whether current round is accepted
- whether next round is allowed

#### TASK-GOV-007-003: Generate Next Allowed Action

Type: execution

Generate:

```text
runtime/iteration_loop/NEXT_ALLOWED_ACTION.md
```

Possible actions:

- continue current round
- retry failed task
- run missing verification
- request human decision
- start next ready round
- stop due to drift

#### TASK-GOV-007-004: Test Goal State Engine

Type: test

Test scenarios:

- round completed and accepted
- round completed but verification failed
- task incomplete
- forbidden drift detected
- blocked dependency

#### TASK-GOV-007-005: Acceptance - Workbench Knows Whether To Continue

Type: collaboration acceptance

Acceptance criteria:

- Workbench does not confuse task completion with round completion
- Workbench does not confuse round completion with module completion
- next allowed action reflects verification result
- failed verification prevents next round

Small module completion:

```text
Goal State Engine is complete.
Workbench can now know where it is and what action is allowed next.
```

## ROUND-GOV-008: Next Codex Context Generator

### Goal

Generate the next Codex context from real Workbench state, not from memory or chat assumptions.

### Module Unit

```text
Next Context Generator
```

### Tasks

#### TASK-GOV-008-001: Generate Next Round Context

Type: execution

Generate:

```text
runtime/iteration_loop/CODEX_NEXT_CONTEXT.md
```

It should include:

- previous round result
- previous file changes
- previous verification result
- previous acceptance result
- current queue state
- current goal state
- unresolved risks
- next round goal
- next round tasks
- allowed scope
- forbidden scope
- verification plan

#### TASK-GOV-008-002: Generate Next Codex Task Brief

Type: execution

Generate:

```text
runtime/iteration_loop/NEXT_CODEX_TASK_BRIEF.md
```

It should be short enough for Codex to use directly, but complete enough to prevent drift.

#### TASK-GOV-008-003: Test Next Context Generation

Type: test

Test scenarios:

- previous round passed
- previous round failed
- previous round blocked by forbidden change
- no next round exists
- next round dependency not complete

#### TASK-GOV-008-004: Acceptance - Next Context Is Safe To Inject

Type: collaboration acceptance

Acceptance criteria:

- context includes only relevant previous state
- context includes clear current task
- context includes explicit allowed and forbidden scope
- context includes verification requirements
- context does not authorize blocked rounds

Small module completion:

```text
Next Context Generator is complete.
Workbench can now prepare Codex for the next round.
```

## ROUND-GOV-009: Iteration Orchestrator

### Goal

Connect registry, validator, context injection, result import, observer, verification, goal state, and next-context generation into one controlled loop.

### Module Unit

```text
Codex Iteration Governance Loop
```

### Tasks

#### TASK-GOV-009-001: Implement One-Round Orchestration

Type: execution

Flow:

```text
pick ready round
load package
run pre-execution validator
generate Codex task brief
mark round running
wait for/import Codex result
run observer
run verification gate
update goal state
generate next allowed action
write round result
```

#### TASK-GOV-009-002: Implement Stop-On-Failure

Type: execution

Stop conditions:

- validation failed
- Codex result missing
- forbidden scope touched
- required tests missing
- verification failed
- acceptance failed
- no next allowed action

#### TASK-GOV-009-003: Implement Status Updates

Type: execution

Update:

- queue round status
- task status
- current round state
- final round result

Statuses:

```text
ready
running
completed
blocked
failed
accepted
```

#### TASK-GOV-009-004: Test One-Round Loop

Type: test

Test scenarios:

- successful round
- validation blocked
- Codex result missing
- verification failed
- accepted round unlocks dependent round

#### TASK-GOV-009-005: Acceptance - Workbench Drives One Iteration

Type: collaboration acceptance

Acceptance criteria:

- Workbench can select one ready round
- Workbench can prepare Codex context
- Workbench can import result
- Workbench can audit and verify
- Workbench can decide whether next round is allowed

Medium module completion:

```text
Codex Iteration Governance Loop MVP is complete.
Workbench can now drive one controlled Codex iteration.
```

## ROUND-GOV-010: Control Room UI

### Goal

Expose the governance loop in a human-readable workbench UI.

### Module Unit

```text
Governance Control Room
```

### Tasks

#### TASK-GOV-010-001: Build Control Room Shell

Type: execution

UI sections:

- current round
- current task
- queue status
- validation result
- observer result
- verification result
- goal state
- next allowed action

#### TASK-GOV-010-002: Add Queue Monitor

Type: execution

Display:

- backlog
- ready
- running
- blocked
- completed
- failed

#### TASK-GOV-010-003: Add Verification And Observer Panels

Type: execution

Display:

- latest file changes
- forbidden scope warnings
- latest test status
- acceptance result
- rollback manifest status

#### TASK-GOV-010-004: Test Control Room UI

Type: test

Verify:

- UI opens
- empty state is stable
- current round renders
- verification result renders
- observer warning renders

#### TASK-GOV-010-005: Acceptance - Human Can See Governance State

Type: collaboration acceptance

Acceptance criteria:

- user can see what Codex did
- user can see whether Workbench accepted it
- user can see why next round is or is not allowed
- user can see next-round context location

Medium module completion:

```text
Governance Control Room is complete.
Human can now observe and supervise the Codex iteration loop.
```

## ROUND-GOV-011: Memory And Lessons

### Goal

Persist useful results, failures, and process lessons so Workbench improves across rounds.

### Module Unit

```text
Governance Memory Layer
```

### Tasks

#### TASK-GOV-011-001: Generate Round Archive

Type: execution

Archive:

- round package
- Codex result
- observer output
- verification output
- goal state
- next allowed action
- final round result

Expected output:

```text
memory/releases/{round_id}/
```

#### TASK-GOV-011-002: Generate Lessons Learned

Type: execution

Generate:

```text
memory/lessons/{round_id}_LESSONS_LEARNED.md
```

Include:

- what worked
- what failed
- what should be reused
- what should be avoided
- next improvement suggestion

#### TASK-GOV-011-003: Generate Capability Delta

Type: execution

Generate:

```text
memory/capability/{round_id}_CAPABILITY_DELTA.md
```

Include:

- new capabilities added
- capabilities improved
- capabilities still missing
- next recommended round

#### TASK-GOV-011-004: Test Memory Outputs

Type: test

Verify:

- archive created
- lesson file created
- capability delta created
- failed round produces failure lessons
- accepted round produces reusable lessons

#### TASK-GOV-011-005: Acceptance - Workbench Learns From A Round

Type: collaboration acceptance

Acceptance criteria:

- accepted rounds are archived
- failed rounds are not lost
- lessons are available for next context generation
- capability map can be updated from round result

Medium module completion:

```text
Governance Memory Layer is complete.
Workbench can now learn from Codex iterations.
```

## ROUND-GOV-012: DaDa Mini Pipeline Validation

### Goal

Use a real DaDa mini feature to validate the full Workbench x Codex governance loop.

### Module Unit

```text
DaDa Mini Product Execution Pipeline
```

### Suggested Feature

```text
DaDa Fleet UI - Driver Status Card
```

### Tasks

#### TASK-GOV-012-001: Create DaDa Mini Feature Round Package

Type: execution

Package includes:

- feature goal
- allowed UI scope
- forbidden backend scope
- task list
- verification plan
- acceptance criteria

#### TASK-GOV-012-002: Run Pre-Execution Validation

Type: test

Verify:

- DaDa package is valid
- forbidden backend scope is explicit
- UI-only boundary is clear

#### TASK-GOV-012-003: Generate Codex Context For DaDa Task

Type: execution

Generate:

- Codex task brief
- execution boundary
- next context

#### TASK-GOV-012-004: Import Codex DaDa Result

Type: execution

Import:

- result package
- patch summary
- test output
- changed files

#### TASK-GOV-012-005: Verify DaDa Mini Feature

Type: test

Verify:

- UI renders
- driver status card displays expected states
- no forbidden backend files changed
- mobile layout is stable
- required test evidence exists

#### TASK-GOV-012-006: Acceptance - Full Loop Works On Real Product Task

Type: collaboration acceptance

Acceptance criteria:

- Workbench selected task
- Workbench generated context
- Codex executed task
- Workbench imported result
- Workbench observed real changes
- Workbench verified result
- Workbench generated next allowed action
- Workbench archived the round

Large module completion:

```text
DaDa Mini Product Execution Pipeline is complete.
Workbench has proven it can govern Codex on a real product task.
```

## 5. Module Composition

### Small Modules

```text
Round Package Registry
Pre-Execution Gate
Codex Task Brief Generator
Codex Result Importer
Execution Observer
Verification Authority
Goal State Engine
Next Context Generator
```

### Medium Modules

```text
Codex Iteration Governance Loop MVP
= Registry
+ Validator
+ Context Injection
+ Result Import
+ Observer
+ Verification
+ Goal State
+ Next Context
```

```text
Governance Control Room
= Queue Monitor
+ Current Round View
+ Validation View
+ Observer View
+ Verification View
+ Goal State View
+ Next Action View
```

### Large Module

```text
AI Product Execution OS Alpha
= Codex Iteration Governance Loop MVP
+ Governance Control Room
+ Memory / Lessons
+ DaDa Mini Pipeline Validation
```

## 6. Recommended Execution Order

High-quality mode:

```text
Run one round at a time.
Stop on failure.
Require verification.
Require acceptance.
```

Balanced mode:

```text
Run up to two rounds per session.
Stop on first failed verification.
Do not continue into dependent rounds unless acceptance passes.
```

Do not run all rounds at once.

## 7. Suggested First Implementation Batch

Start with:

```text
ROUND-GOV-001: Local Round Package Standard
ROUND-GOV-002: Pre-Execution Validator
ROUND-GOV-003: Codex Context Injection
```

These three rounds give Workbench the minimum authority to:

- know what should be executed
- decide whether Codex may start
- generate bounded Codex context

Then continue with:

```text
ROUND-GOV-004: Codex Result Importer
ROUND-GOV-005: Observer / Flight Recorder
ROUND-GOV-006: Compliance And Verification Gate
```

These three rounds give Workbench the authority to:

- read what Codex claimed
- inspect what Codex actually changed
- judge whether the work is acceptable

Then build:

```text
ROUND-GOV-007: Goal State And Next Allowed Action
ROUND-GOV-008: Next Codex Context Generator
ROUND-GOV-009: Iteration Orchestrator
```

These three rounds create the real iteration loop.

Finally:

```text
ROUND-GOV-010: Control Room UI
ROUND-GOV-011: Memory And Lessons
ROUND-GOV-012: DaDa Mini Pipeline Validation
```

These rounds turn the loop into a usable workbench and validate it on a real product module.

## 8. Definition Of Done For The Whole Upgrade

This roadmap is complete when Workbench can:

- read a ready round package
- validate it before execution
- generate Codex task context
- import Codex result
- inspect actual file changes
- compare changes against allowed and forbidden scope
- run or collect verification evidence
- decide accepted / blocked / failed
- generate next allowed action
- generate next Codex context
- archive the round
- surface the state in a Control Room
- validate the full loop on one DaDa mini feature

Final target:

```text
Workbench drives Codex forward one verified step at a time.
```
