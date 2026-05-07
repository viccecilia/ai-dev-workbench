# Codex Output Contract

Codex must write execution results into:

```text
runtime/results/ROUND-CODEX-001/
  RESULT.json
  PATCH_SUMMARY.md
  TEST_OUTPUT.md
  CONCLUSION.md
```

`RESULT.json` must include:

```json
{
  "round_id": "ROUND-CODEX-001",
  "declared_completion": true,
  "files_changed": [],
  "commands_run": [],
  "tests_run": [],
  "known_risks": []
}
```

Rules:

- Do not approve your own completion.
- Do not modify files outside CODEX_ALLOWED_SCOPE.md.
- Do not modify files listed in CODEX_FORBIDDEN_SCOPE.md.
- If a required test cannot be run, record that explicitly in TEST_OUTPUT.md and CONCLUSION.md.
- Workbench Gate decides accepted / failed after collecting these artifacts.
