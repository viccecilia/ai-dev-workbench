# ACCEPTANCE CRITERIA

- `runtime/test_creation/codex_test_marker.txt` exists.
- Marker file content is exactly `created by codex`.
- `runtime/codex_tasks/ROUND-CODEX-TEST-001/codex_output/RESULT.json` exists.
- `PATCH_SUMMARY.md`, `TEST_OUTPUT.md`, and `CONCLUSION.md` exist in the same `codex_output/` directory.
- `RESULT.json` has:
  - `round_id = ROUND-CODEX-TEST-001`
  - `task_id = TASK-CODEX-TEST-001-MARKER`
  - `declared_completion = true`
  - `files_changed` includes `runtime/test_creation/codex_test_marker.txt`
- Workbench Gate, not Codex, decides accepted / failed.
