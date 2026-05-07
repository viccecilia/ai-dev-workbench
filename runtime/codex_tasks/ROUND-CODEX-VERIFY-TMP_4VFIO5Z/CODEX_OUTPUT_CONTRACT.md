# Codex Output Contract

Codex must write execution results into:

```text
runtime/codex_tasks/ROUND-CODEX-VERIFY-TMP_4VFIO5Z/codex_output/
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
  "round_id": "ROUND-CODEX-VERIFY-TMP_4VFIO5Z",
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
- ROUND_SUMMARY.md must include these exact markdown headings:
  - `## What Changed`
  - `## Task Status`
  - `## Verification Result`
  - `## Incomplete Or Risks`
  - `## Next Recommendation`
- TASK_RESULTS/{TASK_ID}_RESULT.md must include these exact markdown headings:
  - `## What Changed`
  - `## Modified Files`
  - `## Verification Command`
  - `## Verification Result`
  - `## Risks / Unfinished`
  - `## Next Recommendation`
- If a required test cannot be run, record that explicitly in TEST_OUTPUT.md and CONCLUSION.md.
- Workbench Gate decides accepted / failed after collecting these artifacts.
