# Codex Output Contract

Codex must write execution results into:

```text
runtime/codex_tasks/ROUND-CODEX-VERIFY-TMPEEVTZBKR/codex_output/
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
  "round_id": "ROUND-CODEX-VERIFY-TMPEEVTZBKR",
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
- Use the required markdown headings exactly as written, including capitalization and punctuation.
- Do not rename `## Verification Result` to `## Verification Notes`.
- Do not write only "done" or "completed"; list the concrete files, validation commands, validation result, risks, and next action.

ROUND_SUMMARY.md must include these exact markdown headings and minimum content:

  - `## What Changed`
    - List every task file changed. Use repository-relative paths that also appear in RESULT.json/PATCH_SUMMARY.md.
  - `## Task Status`
    - State the task id and whether Codex declared completion.
  - `## Verification Result`
    - Include the exact validation command(s) from RESULT.json `tests_run` or `commands_run`.
    - Include the validation result using words such as `passed`, `failed`, `success`, or `ok`.
  - `## Incomplete Or Risks`
    - List known risks or write `No known risks.`
  - `## Next Recommendation`
    - State the next action, for example `proceed with Workbench Gate`, `retry`, or `stop`.

TASK_RESULTS/{TASK_ID}_RESULT.md must include these exact markdown headings and minimum content:

  - `## What Changed`
    - Describe the concrete task change.
  - `## Modified Files`
    - List every modified/created task file using repository-relative paths.
  - `## Verification Command`
    - Include the exact command(s) used for validation.
  - `## Verification Result`
    - Include the validation outcome using words such as `passed`, `failed`, `success`, or `ok`.
  - `## Risks / Unfinished`
    - List risks/unfinished work or write `No known risks.`
  - `## Next Recommendation`
    - State the next action.
- If a required test cannot be run, record that explicitly in TEST_OUTPUT.md and CONCLUSION.md.
- Workbench Gate decides accepted / failed after collecting these artifacts.
