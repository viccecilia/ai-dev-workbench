# Codex Verification Result

Round: `ROUND-CODEX-20260507111116`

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
- forbidden_scope_clean: `False`
- scope_clean: `False`
- summary_exists: `True`
- task_results_exist: `True`
- task_results_have_required_sections: `True`
- summary_has_required_sections: `True`
- summary_has_real_content: `False`
- summary_mentions_modified_files: `False`
- summary_mentions_verification_command: `False`
- summary_mentions_test_result: `True`
- summary_mentions_risks_or_unfinished: `True`
- summary_mentions_next_action: `True`
- summary_consistent_with_result: `False`
- summary_consistent_with_patch: `False`
- summary_quality_passed: `False`

## Artifact Checks

- RESULT.json: `True`
- PATCH_SUMMARY.md: `True`
- TEST_OUTPUT.md: `True`
- CONCLUSION.md: `True`

## Reasons

- files_changed includes a forbidden scope path.
- Scope check failed: Changed files outside allowed scope: runtime/iteration_loop/UI_RUNNER_STATE.json, tests/test_control_room_ui.py, ui/workbench_control_room.py Changed files touched forbidden scope: ui/workbench_control_room.py
- ROUND_SUMMARY.md failed quality checks: summary_has_real_content, summary_mentions_modified_files, summary_mentions_verification_command, summary_consistent_with_result, summary_consistent_with_patch
