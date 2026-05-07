# ACCEPTANCE CRITERIA

- `scripts/codex_task_package_builder.py` exists.
- Unit tests for the builder pass.
- A package is generated at `runtime/codex_tasks/ROUND-CODEX-001/`.
- Generated package includes:
  - `CODEX_TASK_BRIEF.md`
  - `CODEX_ALLOWED_SCOPE.md`
  - `CODEX_FORBIDDEN_SCOPE.md`
  - `CODEX_ACCEPTANCE.md`
  - `CODEX_OUTPUT_CONTRACT.md`
- Forbidden scope is explicit.
- Acceptance criteria are explicit.
- Output contract requires `RESULT.json`, `PATCH_SUMMARY.md`, `TEST_OUTPUT.md`, and `CONCLUSION.md`.
