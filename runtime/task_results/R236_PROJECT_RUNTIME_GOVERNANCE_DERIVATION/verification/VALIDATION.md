# R236 Validation

## Commands

- PASS: `python scripts/project_runtime_policy_generator.py`
- PASS: `python scripts/runtime_stop_condition_generator.py`
- PASS: `python scripts/project_incident_response_generator.py`
- PASS: `python scripts/project_rollback_governance_generator.py`
- PASS: `python scripts/project_runtime_governance_evidence.py`
- PASS: `python -m compileall scripts`

## Artifact Checks

- PASS: `runtime_governance_generated=true`
- PASS: `rollback_governance_generated=true`
- PASS: `incident_response_generated=true`
- PASS: `stop_conditions_generated=true`
- PASS: `runtime_legality_valid=true`
- PASS: `runtime_allowed=false`
- PASS: `automatic_runtime_entry=false`
- PASS: `provider_execution_allowed=false`
- PASS: `training_activation_allowed=false`
- PASS: `uncontrolled_runtime=false`
