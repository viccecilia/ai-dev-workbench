# Local Action Schema

Schema version: `1.0`

Execution mode: `local_action`

This schema defines the first declarative action package format for `ROUND-SYS-006`. It lets a round package state what safe local file action it wants Workbench to perform. The schema is a declaration contract only; executors must still enforce allowed scope before changing files.

## Action Package

```json
{
  "round_id": "ROUND-TEST-006",
  "task_id": "TASK-TEST-006-WRITE-FILE",
  "execution_mode": "local_action",
  "actions": [
    {
      "action_id": "ACTION-001",
      "action_type": "write_file",
      "target_path": "runtime/test_creation/round_test_006_marker.txt",
      "content": "ROUND-SYS-006 local action registry validation passed."
    }
  ]
}
```

Required package fields:

- `round_id`
- `task_id`
- `execution_mode`
- `actions`

`execution_mode` must be `local_action`.

## Allowed Actions

`write_file`

Required fields:

- `action_id`
- `action_type`
- `target_path`
- `content`

Creates or overwrites a text file inside an allowed scope.

`append_file`

Required fields:

- `action_id`
- `action_type`
- `target_path`
- `content`

Appends text to a file inside an allowed scope.

`copy_file`

Required fields:

- `action_id`
- `action_type`
- `source_path`
- `target_path`

Copies a file from an allowed source path to an allowed target path.

`update_json_value`

Required fields:

- `action_id`
- `action_type`
- `target_path`
- `json_path`
- `value`

Updates one JSON value inside an allowed target file.

## Forbidden Actions

These action types are intentionally excluded from the registry:

- `shell_command`
- `arbitrary_python`
- `delete_file`

The first executor implementation must reject any action type that is not explicitly listed in `allowed_action_types`.
