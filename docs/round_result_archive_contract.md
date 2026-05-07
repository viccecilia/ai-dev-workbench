# Round Result Archive Contract

This contract defines the standard result archive for every Workbench round.

All round execution evidence must be written under:

```text
runtime/results/{ROUND_ID}/
```

`{ROUND_ID}` must be the canonical round identifier, for example:

```text
runtime/results/ROUND-AUTO-010/
runtime/results/ROUND-TEST-008/
```

## Required Files

Every completed or attempted round archive should contain:

```text
runtime/results/{ROUND_ID}/
  RESULT.json
  PATCH_SUMMARY.md
  TEST_OUTPUT.md
  CONCLUSION.md
  ROUND_SUMMARY.md
  TASK_RESULTS/
    TASK-xxx.md
```

## File Responsibilities

`RESULT.json`

- Machine-readable round result.
- Includes `round_id`, `task_id`, `status`, `declared_completion`, `files_changed`, `commands_run`, `tests_run`, `known_risks`, and source artifact references when available.

`PATCH_SUMMARY.md`

- Human-readable summary of files or artifacts changed by the round.
- Records whether changes were created by Codex, local_action, local_safe, or another approved executor.

`TEST_OUTPUT.md`

- Test and verification command output for the round.
- Must include skipped or unavailable tests when relevant.

`CONCLUSION.md`

- Short final conclusion from the executor or collector.
- Must not be treated as approval by itself; Workbench Gate remains the authority.

`ROUND_SUMMARY.md`

- Round-level summary for Workbench, ChatGPT, Codex, and future goal generation.
- Includes final status, gate decision, next allowed action, important evidence paths, and residual risks.

`TASK_RESULTS/`

- Per-task evidence folder.
- Contains one Markdown file per task, such as `TASK-001.md` or `TASK-AUTO-010-LOCAL-ACTION.md`.
- Task result files may summarize execution, tests, acceptance checks, risks, and artifacts for that task.

## Archive Rule

Workbench, ChatGPT, and Codex should use `runtime/results/{ROUND_ID}/` as the single local source of truth for round result review.

New round-level result artifacts must not be written as loose files directly under `runtime/results/` unless they are legacy summaries or migration reports.

## Gate Rule

Codex or a local executor may declare completion in `RESULT.json`, but a round is accepted only when Workbench Gate validates the archive evidence and writes a passing gate decision.
