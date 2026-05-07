# TASK LIST

- TASK-TEST-008-MULTI
- execution_mode: local_action

## Execution Task

Run `ACTION_PACKAGE.json` and execute all declared actions in order.

## Test Task

Verify:

- `runtime/test_creation/test008_a.txt` content equals `AB`
- `runtime/test_creation/test008_b.txt` content equals `AB`
- `runtime/test_creation/test008.json` has `status = ok`

## Acceptance Task

Confirm result collection, generic verification, and gate decision.
