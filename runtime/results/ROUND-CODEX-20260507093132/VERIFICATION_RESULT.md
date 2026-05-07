# Codex Verification Result

Round: `ROUND-CODEX-20260507093132`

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
- scope_clean: `False`
- summary_exists: `True`
- task_results_exist: `True`
- task_results_have_required_sections: `True`
- summary_has_required_sections: `True`
- summary_has_real_content: `False`
- summary_mentions_modified_files: `False`
- summary_mentions_verification_command: `True`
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

- Scope check failed: Changed files outside allowed scope: runtime/iteration_loop/NEXT_ALLOWED_ACTION.md, runtime/iteration_loop/UI_RUNNER_STDERR.log, runtime/results/ROUND-CODEX-20260507093132/CODEX_RESULT_INTAKE.json, runtime/results/ROUND-CODEX-20260507093132/CONCLUSION.md, runtime/results/ROUND-CODEX-20260507093132/GATE_DECISION.json, runtime/results/ROUND-CODEX-20260507093132/PATCH_SUMMARY.md, runtime/results/ROUND-CODEX-20260507093132/RESULT.json, runtime/results/ROUND-CODEX-20260507093132/ROUND_SUMMARY.md, runtime/results/ROUND-CODEX-20260507093132/SCOPE_CHECK.json, runtime/results/ROUND-CODEX-20260507093132/SUMMARY_CONSISTENCY_CHECK.json, runtime/results/ROUND-CODEX-20260507093132/TASK_RESULTS/ROUND-CODEX-20260507093132_RESULT.md, runtime/results/ROUND-CODEX-20260507093132/TASK_RESULTS/TASK-CODEX-20260507093132_RESULT.md, runtime/results/ROUND-CODEX-20260507093132/TEST_OUTPUT.md, runtime/results/ROUND-CODEX-20260507093132/VERIFICATION_RESULT.json, runtime/results/ROUND-CODEX-20260507093132/VERIFICATION_RESULT.md, runtime/verification/GATE_DECISION.json, runtime/verification/SCOPE_CHECK.json, runtime/verification/VERIFICATION_RESULT.json, runtime/verification/VERIFICATION_RESULT.md, sandbox_projects/china_charter_miniapp_demo/README.md, sandbox_projects/china_charter_miniapp_demo/index.html, sandbox_projects/china_charter_miniapp_demo/styles.css
- ROUND_SUMMARY.md failed quality checks: summary_has_real_content, summary_mentions_modified_files, summary_consistent_with_result, summary_consistent_with_patch
