# Goal Generation Contract

This contract defines how Workbench may generate `NEXT_GOAL.md` from current runtime state.

Schema path:

```text
runtime/goal_state/goal_generation_schema.json
```

## Input Sources

The goal generator may inspect:

- `workbench_execution_queue/queue.json`
- `runtime/results/`
- `runtime/verification/`
- `runtime/iteration_loop/NEXT_ALLOWED_ACTION.md`
- `runtime/iteration_loop/AUTO_ADVANCE_RESULT.json`

## Output

The generator writes:

```text
runtime/goal_state/NEXT_GOAL.md
```

The output must include:

- `Goal ID`
- `Goal Name`
- `Goal Type`
- `Action Hint`
- `Expected Action Type`
- `Target Scope`
- `Allowed Actions`
- `Forbidden Scope`
- `Expected Output`
- `Acceptance Criteria`

## Safety Limits

Generated goals must use:

- `Goal Type: local_action`

Generated goals may use only these actions:

- `write_file`
- `append_file`
- `copy_file`
- `update_json_value`

Generated goals must align wording with strategy:

- `expansion`: describe adding a new safe artifact and expect `write_file`
- `refinement`: describe updating an existing safe artifact and expect `append_file` or `update_json_value`
- `polish`: describe lightweight polish or verification of an existing artifact and expect `append_file`

Generated goals must not use:

- `shell_command`
- `arbitrary_python`
- `delete_file`
- `network_request`
- `database_write`

Generated goals must not target:

- `scripts/`
- `ui/`
- `runtime/kernel/`
- `*.db`
- database files
- DaDa platform business code
- Codex or DeepSeek API integration logic

Generated expected output paths must stay under:

```text
runtime/test_creation/
```

## Control Rule

The generator must not freely invent high-risk work. It may generate the next goal only from allowed runtime state and only within the safe local-action sandbox.
