# R234 Validation

## Commands

| Command | Result |
| --- | --- |
| python scripts/project_scope_derivation.py | passed |
| python scripts/project_privacy_classifier.py | passed |
| python scripts/dataset_boundary_generator.py | passed |
| python scripts/project_scope_gate_generator.py | passed |
| python scripts/project_scope_privacy_evidence.py | passed |
| python -m compileall scripts | passed |

## Artifact Parse Check

All R234 JSON artifacts parsed successfully:

- PROJECT_SCOPE_POLICY.json
- PROJECT_PRIVACY_CLASSIFICATION.json
- DATASET_BOUNDARY_POLICY.json
- PROJECT_SCOPE_GATE.json
- PROJECT_SCOPE_PRIVACY_EVIDENCE.json

## Key Results

- scope_governance_generated=true
- privacy_governance_generated=true
- dataset_boundary_generated=true
- project_scope_gate_passed=true
- forbidden_scope_enforced=true
- hidden_dataset_ingestion=false
- provider_execution_allowed=false
- training_activation_allowed=false
- automatic_runtime_entry=false

