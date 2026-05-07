# API Context Contract

Round: `ROUND-API-001`

Schema: `runtime/api_context/context_pack_schema.json`

## Purpose

Workbench must send ChatGPT / DeepSeek a standard context pack instead of scattered prompts or isolated error text.

The context pack lets the model judge whether Workbench should:

- continue the current task
- retry the current task
- supplement the current task
- supplement the current round
- stop and request human intervention

## Required Sections

Every API context pack must include:

- `blueprint_context`
- `roadmap_context`
- `round_context`
- `task_context`
- `result_context`
- `error_context`
- `judgment_request`

## Section Definitions

### blueprint_context

Carries the project source of truth:

- `project_id`
- `blueprint_status_path`
- `current_phase`
- `current_layer`
- `completed_capabilities`
- `next_recommendation`

### roadmap_context

Carries project progress and strategy:

- `roadmap_path`
- `current_strategy`
- `strategy_reason`
- `progress_path`
- `total_rounds`
- `accepted_rounds`
- `failed_rounds`
- `blocked_rounds`

### round_context

Carries the active round boundary:

- `round_id`
- `round_name`
- `round_goal`
- `round_package_path`
- `execution_mode`
- `allowed_scope`
- `forbidden_scope`
- `acceptance_criteria`

### task_context

Carries the current task:

- `task_id`
- `task_name`
- `task_goal`
- `task_status`
- `expected_outputs`
- `constraints`

### result_context

Carries local evidence and gate state:

- `result_path`
- `round_summary_path`
- `patch_summary_path`
- `test_output_path`
- `conclusion_path`
- `verification_result_path`
- `gate_decision_path`
- `gate_status`
- `next_allowed_action`

### error_context

Carries failure evidence:

- `has_error`
- `error_type`
- `error_message`
- `failure_type`
- `verification_reasons`
- `scope_drift`
- `retry_count`
- `last_failed_round_id`

### judgment_request

Carries the exact decision requested from the model.

Allowed actions:

- `continue`
- `retry`
- `supplement_task`
- `supplement_round`
- `stop`

Required fields:

- `question`
- `requested_action_options`
- `decision_required`
- `default_safe_action`
- `human_required_if_uncertain`

## Rule

API calls must be based on this context pack shape. The model should not judge from a lone traceback, a partial task prompt, or a single result file.
