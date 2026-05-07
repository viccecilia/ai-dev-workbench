# Codex Task Brief

Generated At: `2026-05-07T18:01:49`

Round ID: `ROUND-CODEX-VERIFY-TMP8ROREYUX`

## Project Blueprint Context

# Project Blueprint Status

Generated At: `2026-05-07T17:05:58`

## Current Blueprint Phase

- phase: `stabilization`
- confidence: `high`
- strategy: `refinement`
- strategy_round_type: `FIX_ROUND`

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

# ROUND-CODEX-VERIFY-TMP8ROREYUX

Goal

## Task List

- TASK-CODEX-UNIT
- execution_mode: codex

## Allowed Scope

See `CODEX_ALLOWED_SCOPE.md`.

## Forbidden Scope

See `CODEX_FORBIDDEN_SCOPE.md`.

## Acceptance Criteria

See `CODEX_ACCEPTANCE.md`.

## Output Contract

See `CODEX_OUTPUT_CONTRACT.md`.

## Required Output Quality Rules

- Read `CODEX_OUTPUT_CONTRACT.md` before writing any output artifact.
- Use every required markdown heading exactly as written.
- Do not replace `## Verification Result` with `## Verification Notes`.
- Do not write a generic completion summary. Include changed file paths, verification command(s), verification result, risks/unfinished work, and next recommendation.
- Make `ROUND_SUMMARY.md`, `PATCH_SUMMARY.md`, `RESULT.json.files_changed`, and `TASK_RESULTS/{TASK_ID}_RESULT.md` consistent with the same task file paths.

## Execution Rule

Read this task package as the source of truth. Do not rely on chat context for hidden requirements.
