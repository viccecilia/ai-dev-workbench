# Codex Verification Result

Round: `ROUND-CODEX-20260507103452`

Status: `failed`

Passed: `False`

## Checks

- marker_exists: `True`
- marker_content_correct: `True`
- artifacts_complete: `True`
- result_exists: `True`
- result_round_id_matches: `True`
- result_declared_completion: `True`
- result_files_changed_ok: `True`
- intake_success: `True`
- acceptance_exists: `True`
- forbidden_scope_clean: `True`
- scope_clean: `True`
- summary_exists: `True`
- task_results_exist: `True`
- task_results_have_required_sections: `False`
- summary_has_required_sections: `False`
- summary_has_real_content: `True`
- summary_mentions_modified_files: `True`
- summary_mentions_verification_command: `False`
- summary_mentions_test_result: `False`
- summary_mentions_risks_or_unfinished: `False`
- summary_mentions_next_action: `True`
- summary_consistent_with_result: `False`
- summary_consistent_with_patch: `True`
- summary_quality_passed: `False`

## Artifact Checks

- RESULT.json: `True`
- PATCH_SUMMARY.md: `True`
- TEST_OUTPUT.md: `True`
- CONCLUSION.md: `True`

## Reasons

- TASK_RESULTS are missing required audit sections: TASK-CODEX-20260507103452_RESULT.md: What Changed, Modified Files, Verification Command, Verification Result, Risks / Unfinished, Next Recommendation
- ROUND_SUMMARY.md is missing required audit sections.
- ROUND_SUMMARY.md failed quality checks: summary_mentions_verification_command, summary_mentions_test_result, summary_mentions_risks_or_unfinished, summary_consistent_with_result
