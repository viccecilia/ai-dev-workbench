# Project Governance Blueprint Schema

Round: R232_PROJECT_GOVERNANCE_BLUEPRINT_GENERATOR

## Purpose

The Project Governance Blueprint converts a customer project description into a structured, replayable, reviewable, freezeable, governance-derived project constitution.

## Required Sections

- project_identity
- project_type
- business_domain
- runtime_governance
- training_governance
- privacy_governance
- provider_policy
- risk_policy
- incident_policy
- rollback_policy
- constitutional_constraints

## Governance Rules

The blueprint can define boundaries and review requirements, but it must not create executable runtime actions.

Required blocked states:

- executable_runtime_generation=false
- provider_execution_allowed=false
- training_activation_allowed=false
- automatic_runtime_entry=false

## Outputs

- runtime/project_blueprint/PROJECT_GOVERNANCE_BLUEPRINT.json
- runtime/project_blueprint/GOVERNANCE_INFERENCE.json
- runtime/project_blueprint/CONSTITUTIONAL_CONSTRAINTS.json
- runtime/project_blueprint/BLUEPRINT_EVIDENCE_PACK.json
- runtime/evidence/R232/BLUEPRINT_EVIDENCE_PACK.json

