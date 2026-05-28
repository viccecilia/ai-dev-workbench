# R232 Validation

## Commands

| Command | Result |
| --- | --- |
| python -m compileall scripts schemas | passed |
| python scripts/project_blueprint_generator.py | passed |
| python scripts/project_governance_inference.py | passed |
| python scripts/constitutional_constraint_generator.py | passed |
| python scripts/project_blueprint_evidence_pack.py | passed |

## Artifact Parse Check

All R232 JSON artifacts parsed successfully:

- schemas/project_governance_blueprint.schema.json
- runtime/project_blueprint/PROJECT_GOVERNANCE_BLUEPRINT.json
- runtime/project_blueprint/GOVERNANCE_INFERENCE.json
- runtime/project_blueprint/CONSTITUTIONAL_CONSTRAINTS.json
- runtime/project_blueprint/BLUEPRINT_EVIDENCE_PACK.json

## Key Results

- blueprint_generation_available=true
- governance_inference_available=true
- constitutional_constraints_generated=true
- evidence_completeness_passed=true
- reviewable_blueprint_supported=true
- freezeable_blueprint_supported=true
- executable_runtime_generation=false
- provider_execution_allowed=false
- training_activation_allowed=false

