# Goal-To-Round Contract

`NEXT_GOAL.md` is the input contract for generating a standard Workbench round package from a user goal.

Default path:

```text
runtime/goal_state/NEXT_GOAL.md
```

## Required Fields

Every goal file must include these fields:

- `Goal ID`
- `Goal Name`
- `Goal Type`
- `Target Scope`
- `Allowed Actions`
- `Forbidden Scope`
- `Expected Output`
- `Acceptance Criteria`

## Supported Goal Types

First version:

- `local_action`

`local_action` goals may generate an `ACTION_PACKAGE.json` that uses the local action registry.

## Allowed Actions

For `local_action`, the first supported action set is:

- `write_file`
- `append_file`
- `copy_file`
- `update_json_value`

## Forbidden Actions

The goal contract must not allow these actions:

- `shell_command`
- `arbitrary_python`
- `delete_file`
- `network_request`
- `database_write`

## Example

```text
Goal ID: GOAL-AUTO-001
Goal Name: Create auto generated marker file
Goal Type: local_action
Target Scope: runtime/test_creation/
Allowed Actions:
- write_file
Forbidden Scope:
- scripts/
- ui/
- runtime/kernel/
- *.db
Expected Output:
- runtime/test_creation/round_auto_001_marker.txt
Acceptance Criteria:
- marker file exists
- marker file contains GOAL-AUTO-001
```

## Planning Rule

The round auto generator must treat `NEXT_GOAL.md` as untrusted input. It may generate a round package only after checking that the goal type and allowed actions are supported, and that expected outputs stay within the declared target scope.
