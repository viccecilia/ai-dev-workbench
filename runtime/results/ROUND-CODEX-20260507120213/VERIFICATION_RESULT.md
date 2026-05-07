# Codex Verification Result

Round: `ROUND-CODEX-20260507120213`

Status: `failed`

Passed: `False`

## Checks

- marker_exists: `True`
- marker_content_correct: `True`
- artifacts_complete: `True`
- result_exists: `True`
- result_round_id_matches: `True`
- result_declared_completion: `False`
- result_files_changed_ok: `True`
- intake_success: `False`
- acceptance_exists: `True`
- forbidden_scope_clean: `True`
- scope_clean: `True`
- summary_exists: `True`
- task_results_exist: `True`
- task_results_have_required_sections: `True`
- summary_has_required_sections: `False`
- summary_has_real_content: `False`
- summary_mentions_modified_files: `False`
- summary_mentions_verification_command: `False`
- summary_mentions_test_result: `False`
- summary_mentions_risks_or_unfinished: `False`
- summary_mentions_next_action: `False`
- summary_consistent_with_result: `False`
- summary_consistent_with_patch: `False`
- summary_quality_passed: `False`

## Artifact Checks

- RESULT.json: `True`
- PATCH_SUMMARY.md: `True`
- TEST_OUTPUT.md: `True`
- CONCLUSION.md: `True`

## Reasons

- Intaked RESULT.json declared_completion is not true.
- Intaked RESULT.json intake_status is not collected.
- ROUND_SUMMARY.md is missing required audit sections.
- ROUND_SUMMARY.md failed quality checks: summary_has_real_content, summary_mentions_modified_files, summary_mentions_verification_command, summary_mentions_test_result, summary_mentions_risks_or_unfinished, summary_mentions_next_action, summary_consistent_with_result, summary_consistent_with_patch
