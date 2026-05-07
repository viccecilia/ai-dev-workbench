# Verification Plan

- `ACTION_PACKAGE.json` exists.
- Registry validation passes.
- `runtime/test_creation/round_auto_new_target_031.txt` reflects the generated `write_file` action after execution.
- Target file content contains `GOAL-NEW-TARGET-031`.
- `RESULT.json` declares completion.
- `RESULT.json` includes `runtime/test_creation/round_auto_new_target_031.txt` in `files_changed`.
- Gate decision passes only after independent verification.
