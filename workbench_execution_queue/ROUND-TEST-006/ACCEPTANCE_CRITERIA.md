# Acceptance Criteria

This round is accepted only if:

- The runner uses `execution_mode = local_action`.
- The runner calls `scripts/local_action_executor.py`.
- The action package passes registry validation.
- The marker file is created by the execution flow.
- The standard result package is generated under `runtime/results/ROUND-TEST-006/`.
- Gate passes only after verification evidence exists.
- No forbidden scope is touched.
