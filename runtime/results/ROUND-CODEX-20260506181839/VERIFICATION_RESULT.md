# Codex Verification Result

Round: `ROUND-CODEX-20260506181839`

Status: `failed`

Passed: `False`

## Checks

- marker_exists: `True`
- marker_content_correct: `True`
- artifacts_complete: `True`
- result_exists: `True`
- result_round_id_matches: `True`
- result_declared_completion: `True`
- result_files_changed_ok: `False`
- intake_success: `True`
- acceptance_exists: `True`
- forbidden_scope_clean: `True`
- scope_clean: `False`
- summary_exists: `True`
- task_results_exist: `True`
- task_results_have_required_sections: `True`
- summary_has_required_sections: `True`
- summary_has_real_content: `True`
- summary_mentions_modified_files: `True`
- summary_mentions_verification_command: `True`
- summary_mentions_test_result: `True`
- summary_mentions_risks_or_unfinished: `True`
- summary_mentions_next_action: `True`
- summary_consistent_with_result: `True`
- summary_consistent_with_patch: `True`
- summary_quality_passed: `True`

## Artifact Checks

- RESULT.json: `True`
- PATCH_SUMMARY.md: `True`
- TEST_OUTPUT.md: `True`
- CONCLUSION.md: `True`

## Reasons

- Intaked RESULT.json files_changed does not include marker file.
- Scope check failed: LATEST_FILE_CHANGES.json belongs to a different round: ROUND-AUTO-20260506122741. No changed files were found in observer output.
