# R234 Summary

## What Changed

R234 derives project-specific scope governance from the approved frozen constitution. It generates read/write scope, forbidden scope, privacy classification, dataset boundary, and a project scope gate.

## Generated Governance Files

- runtime/project_scope_privacy/PROJECT_SCOPE_POLICY.json
- runtime/project_scope_privacy/PROJECT_PRIVACY_CLASSIFICATION.json
- runtime/project_scope_privacy/DATASET_BOUNDARY_POLICY.json
- runtime/project_scope_privacy/PROJECT_SCOPE_GATE.json
- runtime/project_scope_privacy/PROJECT_SCOPE_PRIVACY_EVIDENCE.json
- runtime/project_scope_privacy/PROJECT_SCOPE_PRIVACY_SUMMARY.md

## Validation Result

Validation is recorded in `verification/VALIDATION.md`.

## Constitutional Constraints

The derived policy enforces forbidden scope, blocks hidden dataset ingestion, blocks provider execution, blocks training activation, and keeps runtime entry disabled.

## Risks / Limitations

Privacy classification defaults to `restricted` when the approved constitution has unknown or unvalidated privacy data.

## Next Recommendation

Use this scope/privacy evidence as input to project namespace isolation and project adapter generation.

