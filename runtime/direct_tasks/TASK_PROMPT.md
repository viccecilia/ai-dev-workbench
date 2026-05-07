# TASK-R0032-HOTFIX-002E_ARTIFACT_VIEWER_ONLY

## Goal
Fix Artifact Viewer only.

## Confirmed
`scripts/execution_engine_switch.py` already saves API outputs to:

runtime/execution_engine/{task}/API_RESPONSE.md
runtime/execution_engine/{task}/execution_engine_result.json

So do not modify `execution_engine_switch.py`.

## Problem
Control Room Artifact Viewer is still showing old TASK-DVR-005B artifacts from 2026-04-27.

## Scope
Only inspect and modify:

ui/workbench_control_room.py

## Required
1. Read actual `ui/workbench_control_room.py`.
2. Find the existing artifact viewer functions:
   - artifact_groups
   - render_artifact_tree
   - or any code under 产物查看
3. Modify artifact viewer so it includes:
   - runtime/execution_engine/{current_task}/API_RESPONSE.md
   - runtime/execution_engine/{current_task}/execution_engine_result.json
   - runtime/execution_engine/{current_task}/raw_api_response.json
4. The current task should come from the task input value if available.
5. If no current task is available, list all task folders under:
   runtime/execution_engine/
   and show the newest folder first.

## Do not
- modify execution_engine_switch.py
- create patch executor
- modify DaDa
- modify database/auth/backend
- build new architecture

## Verification
Run:
TASK-API-003
Prompt:
API_OK_3

Expected:
Artifact Viewer shows:
runtime/execution_engine/TASK-API-003/API_RESPONSE.md

And content contains:
API_OK_3