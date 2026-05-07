# Codex Task Brief

Generated At: `2026-05-04T20:39:51`

Round ID: `ROUND-CODEX-001`

## Project Blueprint Context

# Project Blueprint Status

Generated At: `2026-05-04T20:16:55`

## Current Blueprint Phase

- phase: `stabilization`
- confidence: `high`
- strategy: `expansion_safe`
- strategy_round_type: `EXPANSION_SAFE_ROUND`

## Progress Counters

- total_rounds: `30`
- accepted_rounds: `29`
- failed_rounds: `0`
- blocked_rounds: `1`
- ready_rounds: `0`
- running_rounds: `0`

## Completed Modules

- Goal to round generator
- General local action verification
- Round result archive
- Local action registry and executor

## Current Layer

Stabilization and polish layer

## Latest Round

- round_id: `ROUND-AUTO-032`
- status: `accepted`
- task_id: `TASK-AUTO-032-LOCAL-ACTION`
- execution_mode: `local_action`

## Round Summary Evidence

- summaries_count: `1`
- recent_summaries: `ROUND-AUTO-032`

## Next Recommendation

- decision: `repair`
- reason: Blocked rounds exist and no ready round is available; resolve queue blockers first.

## Sync Sources

- PROJECT_PROGRESS.json
- runtime/results/*/ROUND_SUMMARY.md


## Round Goal

# ROUND-CODEX-001

Build the MVP Codex Execution Bridge task package generator.

This round does not call Codex or modify the runner. It only proves that Workbench can generate a standard Codex-readable task package from a local round package, project blueprint status, allowed scope, forbidden scope, and acceptance criteria.


## Task List

# TASK LIST

- TASK-CODEX-001-001
- execution_mode: codex_task_package

## Execution Task

Create `scripts/codex_task_package_builder.py`.

The builder must read:

- `workbench_execution_queue/{ROUND_ID}/ROUND_GOAL.md`
- `workbench_execution_queue/{ROUND_ID}/TASK_LIST.md`
- `workbench_execution_queue/{ROUND_ID}/ALLOWED_SCOPE.md`
- `workbench_execution_queue/{ROUND_ID}/FORBIDDEN_SCOPE.md`
- `workbench_execution_queue/{ROUND_ID}/ACCEPTANCE_CRITERIA.md`
- `runtime/project_state/PROJECT_BLUEPRINT_STATUS.md` or the project workspace equivalent

It must write:

```text
runtime/codex_tasks/{ROUND_ID}/
  CODEX_TASK_BRIEF.md
  CODEX_ALLOWED_SCOPE.md
  CODEX_FORBIDDEN_SCOPE.md
  CODEX_ACCEPTANCE.md
  CODEX_OUTPUT_CONTRACT.md
```

## Test Task

Run unit tests for the package builder and generate a real package for `ROUND-CODEX-001`.

## Acceptance Task

Confirm that Codex can execute from the generated package without relying on hidden chat context.


## Allowed Scope

See `CODEX_ALLOWED_SCOPE.md`.

## Forbidden Scope

See `CODEX_FORBIDDEN_SCOPE.md`.

## Acceptance Criteria

See `CODEX_ACCEPTANCE.md`.

## Output Contract

See `CODEX_OUTPUT_CONTRACT.md`.

## Execution Rule

Read this task package as the source of truth. Do not rely on chat context for hidden requirements.
