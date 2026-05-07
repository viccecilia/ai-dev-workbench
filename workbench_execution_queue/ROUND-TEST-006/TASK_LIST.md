# TASK LIST

- TASK-TEST-006-WRITE-FILE
- execution_mode: local_action

## Execution Task

Run the declared local action package:

```text
workbench_execution_queue/ROUND-TEST-006/ACTION_PACKAGE.json
```

The action package must create or overwrite:

```text
runtime/test_creation/round_test_006_marker.txt
```

## Test Task

Confirm that the marker file exists and contains:

```text
ROUND-SYS-006 local action registry validation passed.
```

## Acceptance Task

Confirm that `round_result_collector` can collect the executor output and that Workbench Gate can evaluate the result.
