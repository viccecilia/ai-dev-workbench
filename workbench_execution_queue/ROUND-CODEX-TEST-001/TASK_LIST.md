# TASK LIST

- TASK-CODEX-TEST-001-MARKER
- execution_mode: codex

## Execution Task

Create or overwrite:

```text
runtime/test_creation/codex_test_marker.txt
```

with exactly:

```text
created by codex
```

## Result Artifact Task

After making the file change, write the required Codex output files into:

```text
runtime/codex_tasks/ROUND-CODEX-TEST-001/codex_output/
```

Required files:

- `RESULT.json`
- `PATCH_SUMMARY.md`
- `TEST_OUTPUT.md`
- `CONCLUSION.md`

## Acceptance Task

Workbench will intake the Codex output and decide pass/fail through Gate. Codex must not mark the round accepted.
