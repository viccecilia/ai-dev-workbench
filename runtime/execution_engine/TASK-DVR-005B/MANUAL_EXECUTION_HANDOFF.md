# Manual Execution Handoff

## Task

`TASK-DVR-005B`

## Engine

`deepseek_api`

## Instruction

Copy the prompt below into the selected execution engine.

After execution, make sure the target project writes outputs to:

```text
runtime/results/TASK-DVR-005B/
```

Then run in Workbench:

```powershell
python -m scripts.target_project_result_importer --task TASK-DVR-005B
python -m scripts.codex_result_review_bridge --task TASK-DVR-005B
```

---

# Prompt To Copy

# NEXT EXECUTION PROMPT

## Recommended Engine

`manual_chatgpt_plus`

Engine type: `manual`  
Autonomy: `prompt_only`  
Cost mode: `cheapest`

## Project Path

```text
C:\PycharmProjects\pythonProject - 1\planfome
```

## Previous Task

```text
TASK-DVR-005A
```

Previous status:

```text
status=approved_with_warning
recommendation=pass_with_warning
confidence=72
```

Warning signals:

- review_warning

## Current Task

```text
TASK-DVR-005B
```

## Goal

Fix driver bottom navigation visibility and validate calendar page access.

## Strict Boundary

Allowed scan scope:

```text
portal_driver/
driver_app/
ui/
```

Do NOT scan full repository.

Do NOT touch:

```text
backend logic
database schema
API routes
parser logic
order lifecycle
dispatch logic
auth/login logic
upload backend
location backend
finance logic
```

Only modify files directly required by this task.

## Required Output

Write outputs to:

```text
runtime/results/TASK-DVR-005B/
```

Required files:

```text
result.json
verification.json
logs.txt
patch.diff
```

`result.json` must include:

```json
{
  "task_id": "TASK-DVR-005B",
  "status": "completed",
  "files_changed": [],
  "summary": "",
  "ui_only_confirmed": true,
  "backend_files_touched": false,
  "manual_check_needed": true,
  "next_recommendation": ""
}
```

## Context From Previous Task

Workbench result dir:

```text
C:\PycharmProjects\AI_dev_workbench_v4_slim\runtime\results\TASK-DVR-005A
```

Workbench review dir:

```text
C:\PycharmProjects\AI_dev_workbench_v4_slim\runtime\codex_result_review\TASK-DVR-005A
```

Workbench visual dir:

```text
C:\PycharmProjects\AI_dev_workbench_v4_slim\runtime\visual_review\TASK-DVR-005A
```

## Execution Rule

Do not explain only. Actually write the required files.

If blocked, still write `result.json` with a clear blocker.

