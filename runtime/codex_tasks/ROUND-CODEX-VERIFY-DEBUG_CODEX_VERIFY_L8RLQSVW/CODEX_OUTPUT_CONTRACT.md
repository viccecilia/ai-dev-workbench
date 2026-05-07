# Codex Output Contract

Codex must write execution results into:

```text
runtime/codex_tasks/ROUND-CODEX-VERIFY-DEBUG_CODEX_VERIFY_L8RLQSVW/codex_output/
  RESULT.json
  PATCH_SUMMARY.md
  TEST_OUTPUT.md
  CONCLUSION.md
  ROUND_SUMMARY.md
  TASK_RESULTS/
    {TASK_ID}_RESULT.md
```

`RESULT.json` must include:

```json
{
  "round_id": "ROUND-CODEX-VERIFY-DEBUG_CODEX_VERIFY_L8RLQSVW",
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
- ROUND_SUMMARY.md must summarize what changed, task status, verification notes, risks, and next recommendation.
- TASK_RESULTS/{TASK_ID}_RESULT.md must summarize the individual task result and evidence.
- If a required test cannot be run, record that explicitly in TEST_OUTPUT.md and CONCLUSION.md.
- Workbench Gate decides accepted / failed after collecting these artifacts.
