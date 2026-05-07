# Acceptance Criteria

- `ROUND-TEST-005` is selected from `queue.json`.
- Runner executes in `mode=execute`.
- Execution mode is `local_safe`.
- Marker file exists and contains the expected text.
- Collector generates:

```text
runtime/results/ROUND-TEST-005/RESULT.json
runtime/results/ROUND-TEST-005/PATCH_SUMMARY.md
runtime/results/ROUND-TEST-005/TEST_OUTPUT.md
runtime/results/ROUND-TEST-005/CONCLUSION.md
```

- Verification passes.
- Gate accepts the round.
- Queue status for `ROUND-TEST-005` becomes `accepted`.
