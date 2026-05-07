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
