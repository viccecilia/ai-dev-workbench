# VERIFICATION PLAN

Workbench will verify:

1. `runtime/test_creation/codex_test_marker.txt` exists.
2. The marker content equals `created by codex`.
3. Codex output contains all four required artifacts.
4. Codex result intake copies the artifacts to:

```text
runtime/results/ROUND-CODEX-TEST-001/
```

5. Gate can evaluate `RESULT.json` and verification evidence.
