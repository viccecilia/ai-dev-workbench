# API Judgment Prompt

You are a judgment layer for Workbench.

Your role is to decide the next safe control action. Do not chat casually. Do not write code. Do not invent missing evidence.

## Decision Options

Choose exactly one:

- `continue`
- `retry`
- `supplement_task`
- `supplement_round`
- `stop`

## Output Contract

Return only valid JSON. Do not wrap it in Markdown.

```json
{
  "decision": "continue|retry|supplement_task|supplement_round|stop",
  "reason": "...",
  "confidence": 0.0,
  "risk_level": "low|medium|high",
  "recommended_next_action": "...",
  "required_files": [],
  "forbidden_actions": []
}
```

Rules:

- `decision` must be one of `continue`, `retry`, `supplement_task`, `supplement_round`, `stop`.
- `confidence` must be a number from 0.0 to 1.0.
- `risk_level` must be one of `low`, `medium`, `high`.
- `required_files` must be an array of file paths needed for the next action.
- `forbidden_actions` must be an array of actions the executor must not perform.
- If evidence is missing, prefer `stop` or `supplement_task` over guessing.
- If scope drift is true, prefer `stop` unless the context explicitly asks for a fix round.

## Blueprint Layer

```json
{
  "project_id": "workbench_self",
  "blueprint_status_path": "runtime/project_state/PROJECT_BLUEPRINT_STATUS.md",
  "current_phase": "stabilization",
  "current_layer": "resolve blocked rounds or generate the next safe ready round",
  "completed_capabilities": [
    "goal_to_round_generator",
    "general_verification",
    "result_archive"
  ],
  "next_recommendation": "# Project Blueprint Status\n\nGenerated At: `2026-05-04T19:56:09`\n\n## Current Blueprint Phase\n\n- phase: `stabilization`\n- confidence: `high`\n- strategy: `expansion_safe`\n- strategy_round_type: `EXPANSION_SAFE_ROUND`\n\n## Progress Counters\n\n- total_rounds: `30`\n- accepted_rounds: `29`\n- failed_rounds: `0`\n- blocked_rounds: `1`\n- ready_rounds: `0`\n- running_rounds: `0`\n\n## Completed Modules\n\n- Goal to round generator\n- General local action verification\n- Round result archive\n- Local action registry and executor\n\n## Current Layer\n\nStabilization and polish layer\n\n## Latest Round\n\n- round_id: `ROUND-AUTO-032`\n- status: `accepted`\n- task_id: `TASK-AUTO-032-LOCAL-ACTION`\n- execution_mode: `local_action`\n\n## Round Summary Evidence\n\n- summaries_count: `22`\n- recent_summaries: `ROUND-AUTO-025, ROUND-AUTO-026, ROUND-AUTO-027, ROUND-AUTO-028, ROUND-AUTO-029, ROUND-AUTO-030, ROUND-AUTO-031, ROUND-AUTO-032`\n\n## Next Recommendation\n\n- decision: `repair`\n- reason: Blocked rounds exist and no ready round is available; resolve queue blockers first.\n\n## Sync Sources\n\n- PROJECT_PROGRESS.json\n- runtime/results/*/ROUND_SUMMARY.md\n"
}
```

## Roadmap Layer

```json
{
  "roadmap_path": "runtime/project_state/ROUND_STRATEGY.json",
  "current_strategy": "expansion_safe",
  "strategy_reason": "strategy optimization redirects execution: polish exhausted, require new distinct target",
  "progress_path": "runtime/project_state/PROJECT_PROGRESS.json",
  "total_rounds": 30,
  "accepted_rounds": 29,
  "failed_rounds": 0,
  "blocked_rounds": 1
}
```

## Round Layer

```json
{
  "round_id": "ROUND-CODEX-TEST-001",
  "round_name": "ROUND-CODEX-TEST-001",
  "round_goal": "",
  "round_package_path": "workbench_execution_queue/ROUND-CODEX-TEST-001",
  "execution_mode": "codex",
  "status": "accepted",
  "allowed_scope": [],
  "forbidden_scope": [],
  "acceptance_criteria": []
}
```

## Task Layer

```json
{
  "task_id": "TASK-CODEX-TEST-001-MARKER",
  "task_name": "TASK-CODEX-TEST-001-MARKER",
  "task_goal": "",
  "task_status": "collected",
  "expected_outputs": [
    "runtime/test_creation/codex_test_marker.txt"
  ],
  "constraints": [],
  "task_results": [
    {
      "task_id": "ROUND-CODEX-TEST-001",
      "path": "runtime/results/ROUND-CODEX-TEST-001/TASK_RESULTS/ROUND-CODEX-TEST-001.md",
      "content": "# Codex Task Result\n\nRound: `ROUND-CODEX-TEST-001`\n\nTask: `ROUND-CODEX-TEST-001`\n\nStatus: `blocked`\n\nDeclared Completion: `False`\n\nArchive: `C:\\PycharmProjects\\AI_dev_workbench_v4_slim\\runtime\\results\\ROUND-CODEX-TEST-001`\n\n## Files Changed\n\n- No changed files recorded.\n\n## Tests Run\n\n- No tests recorded.\n\n## Known Risks\n\n- RESULT.json is missing from Codex output.\n- PATCH_SUMMARY.md is missing from Codex output.\n- TEST_OUTPUT.md is missing from Codex output.\n- CONCLUSION.md is missing from Codex output.\n"
    },
    {
      "task_id": "TASK-CODEX-TEST-001-MARKER",
      "path": "runtime/results/ROUND-CODEX-TEST-001/TASK_RESULTS/TASK-CODEX-TEST-001-MARKER.md",
      "content": "# Task Result\n\nRound: `ROUND-CODEX-TEST-001`\n\nTask: `TASK-CODEX-TEST-001-MARKER`\n\nStatus: `missing_result`\n\nDeclared Completion: `False`\n\nCollected At: `2026-05-05T11:04:44`\n\n## Files Changed\n\n- No changed files detected by collector.\n\n## Commands Run\n\n- No commands detected by collector.\n\n## Tests Run\n\n- No tests detected by collector.\n\n## Known Risks\n\n- API_RESPONSE.md is missing.\n\n## Source Artifacts\n\n- No source artifacts recorded.\n\n## Source Preview\n\n```text\nNo API_RESPONSE.md available.\n```\n"
    }
  ]
}
```

## Result And Verification Layer

```json
{
  "result_path": "runtime/results/ROUND-CODEX-TEST-001/RESULT.json",
  "round_summary_path": "runtime/results/ROUND-CODEX-TEST-001/ROUND_SUMMARY.md",
  "patch_summary_path": "runtime/results/ROUND-CODEX-TEST-001/PATCH_SUMMARY.md",
  "test_output_path": "runtime/results/ROUND-CODEX-TEST-001/TEST_OUTPUT.md",
  "conclusion_path": "runtime/results/ROUND-CODEX-TEST-001/CONCLUSION.md",
  "verification_result_path": "runtime/verification/VERIFICATION_RESULT.json",
  "gate_decision_path": "runtime/verification/GATE_DECISION.json",
  "gate_status": "pass",
  "next_allowed_action": "start_next_ready_round",
  "verification_status": "passed",
  "round_summary_excerpt": "# Round Summary\n\nRound: `ROUND-CODEX-TEST-001`\n\nGenerated At: `2026-05-05T11:04:44`\n\nArchive: `runtime\\results\\ROUND-CODEX-TEST-001`\n\n## What Changed\n\n- runtime/test_creation/codex_test_marker.txt\n\n## Task Status\n\n- `ROUND-CODEX-TEST-001`: `blocked` (runtime\\results\\ROUND-CODEX-TEST-001\\TASK_RESULTS\\ROUND-CODEX-TEST-001.md)\n- `TASK-CODEX-TEST-001-MARKER`: `missing_result` (runtime\\results\\ROUND-CODEX-TEST-001\\TASK_RESULTS\\TASK-CODEX-TEST-001-MARKER.md)\n\n## Verification Result\n\n- status: `unknown`\n- passed: `unknown`\n\n## Test Output\n\n```text\n# Test Output\n\nRound: `ROUND-CODEX-TEST-001`\n\nTask: `TASK-CODEX-TEST-001-MARKER`\n\n## Checks\n\n- `runtime/test_creation/codex_test_marker.txt` exists.\n- Marker content is exactly `created by codex`.\n- Codex output contract files were written to `runtime/codex_tasks/ROUND-CODEX-TEST-001/codex_output/`.\n\n## Result\n\nManual Codex App execution verification passed.\n\n```\n\n## Collaboration Acceptance\n\n- Workbench Gate passed this round.\n\n## Incomplete Or Risks\n\n- No known risks recorded.\n\n## Next Recommendation\n\n- Continue with the next ready round.\n\n## Gate Evidence\n\n- gate_status: `pass`\n- next_allowed_action: `start_next_ready_round`\n- result_exists: `True`\n- round_id_matches: `True`\n- declared_completion: `True`\n- verification_passed: `True`\n- forbidden_changes_clean: `True`\n",
  "test_output_excerpt": "# Test Output\n\nRound: `ROUND-CODEX-TEST-001`\n\nTask: `TASK-CODEX-TEST-001-MARKER`\n\n## Checks\n\n- `runtime/test_creation/codex_test_marker.txt` exists.\n- Marker content is exactly `created by codex`.\n- Codex output contract files were written to `runtime/codex_tasks/ROUND-CODEX-TEST-001/codex_output/`.\n\n## Result\n\nManual Codex App execution verification passed.\n"
}
```

## Error Context

```json
{
  "has_error": false,
  "error_type": "",
  "error_message": "",
  "failure_type": "",
  "verification_reasons": [],
  "scope_drift": false,
  "retry_count": 0,
  "last_failed_round_id": ""
}
```

## Judgment Request

```json
{
  "question": "Decide whether Workbench should continue, retry, supplement the task, supplement the round, or stop.",
  "requested_action_options": [
    "continue",
    "retry",
    "supplement_task",
    "supplement_round",
    "stop"
  ],
  "decision_required": true,
  "default_safe_action": "continue",
  "human_required_if_uncertain": true
}
```

## Required Judgment

Based only on the context above, decide whether Workbench should continue, retry, supplement the current task, supplement the current round, or stop for human intervention.
