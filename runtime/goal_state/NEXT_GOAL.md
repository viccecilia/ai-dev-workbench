Goal ID: GOAL-NEW-TARGET-20260507182453
Goal Name: Create a new safe target after ROUND-CODEX-20260507182452
Goal Type: local_action
Reason: strategy_redirect_new_target
Action Hint: redirect execution to a new isolated local artifact after repeated low-value polish.
Expected Action Type: write_file
Target Scope: runtime/test_creation/
Allowed Actions:
- write_file
Forbidden Scope:
- scripts/
- ui/
- runtime/kernel/
- *.db
Expected Output:
- runtime/test_creation/round_auto_new_target_20260507182453.txt
Acceptance Criteria:
- new target file exists
- new target file contains GOAL-NEW-TARGET-20260507182453
- new target path does not reuse the previous polish marker
