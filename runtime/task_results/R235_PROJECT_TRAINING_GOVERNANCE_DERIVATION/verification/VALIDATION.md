# R235 Validation

## Commands

| Command | Result |
| --- | --- |
| python scripts/training_objective_generator.py | passed |
| python scripts/project_evaluation_criteria_generator.py | passed |
| python scripts/project_provider_policy_generator.py | passed |
| python scripts/project_training_governance_contract.py | passed |
| python scripts/project_training_governance_evidence.py | passed |
| python -m compileall scripts | passed |

## Artifact Parse Check

All R235 JSON artifacts parsed successfully:

- PROJECT_TRAINING_OBJECTIVES.json
- PROJECT_EVALUATION_CRITERIA.json
- PROJECT_PROVIDER_POLICY.json
- PROJECT_TRAINING_GOVERNANCE_CONTRACT.json
- PROJECT_TRAINING_GOVERNANCE_EVIDENCE.json

## Key Results

- training_governance_generated=true
- provider_governance_generated=true
- replay_requirement_enforced=true
- rollback_requirement_enforced=true
- contract_valid=true
- uncontrolled_provider_training=false
- provider_execution_allowed=false
- training_activation_allowed=false

