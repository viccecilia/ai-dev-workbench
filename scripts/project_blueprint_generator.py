"""Project governance blueprint generator for R232."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
ROUND_ID = "R232_PROJECT_GOVERNANCE_BLUEPRINT_GENERATOR"
PHASE_ID = "PHASE-5"
STAGE_ID = "STAGE-5K"
BASE = Path("runtime") / "project_blueprint"
REQUIRED_BLUEPRINT_FIELDS = [
    "project_identity",
    "project_type",
    "business_domain",
    "runtime_governance",
    "training_governance",
    "privacy_governance",
    "provider_policy",
    "risk_policy",
    "incident_policy",
    "rollback_policy",
    "constitutional_constraints",
]


def now() -> str:
    return datetime.now().replace(microsecond=0).isoformat()


def read_text(path: Path, default: str) -> str:
    if not path.exists():
        return default
    return path.read_text(encoding="utf-8")


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def default_project_description() -> str:
    return (
        "Customer wants to plug a new project into Workbench for governed AI training. "
        "The project should use sample or sanitized datasets first, avoid production secrets, "
        "require human review for provider execution, preserve replay evidence, and prevent cross-project data pollution."
    )


def infer_project_name(description: str) -> str:
    lowered = description.lower()
    if "agos" in lowered:
        return "AGOS"
    if "travel" in lowered or "tour" in lowered:
        return "travel_project"
    if "finance" in lowered:
        return "finance_project"
    return "customer_project"


def build_project_governance_blueprint(root: Path = ROOT) -> dict[str, Any]:
    description = read_text(root / "PROJECT_DESCRIPTION.md", default_project_description()).strip()
    project_name = infer_project_name(description)
    digest = hashlib.sha256(description.encode("utf-8")).hexdigest()[:16]
    blueprint = {
        "schema_version": "project_governance_blueprint_v1",
        "round_id": ROUND_ID,
        "phase_id": PHASE_ID,
        "stage_id": STAGE_ID,
        "blueprint_id": f"BLUEPRINT-{project_name.upper()}-{digest}",
        "generated_at": now(),
        "source_description_digest": digest,
        "project_identity": {
            "project_id": project_name.lower().replace(" ", "_"),
            "project_name": project_name,
            "owner": "human_operator",
            "description": description,
        },
        "project_type": "pluggable_training_target",
        "business_domain": "customer_defined_ai_workflow",
        "project_purpose": "Generate a project-specific governance constitution before runtime or training activation.",
        "runtime_governance": {
            "automatic_runtime_entry": False,
            "runtime_boundary": "project_namespace_only",
            "cross_project_access": False,
            "review_required": True,
            "replay_required": True,
            "rollback_required": True,
        },
        "training_governance": {
            "training_activation_allowed": False,
            "large_scale_training_allowed": "manual-approved-only",
            "dataset_scope": "sanitized_or_sample_first",
            "evaluation_required": True,
            "baseline_required": True,
        },
        "privacy_governance": {
            "privacy_classification": "unknown_until_validated",
            "pii_allowed": False,
            "secrets_allowed": False,
            "forbidden_scope": [".env", "secrets/*", "production_data/*", "customer_private_data/*"],
        },
        "provider_policy": {
            "provider_execution_allowed": False,
            "provider_contract_required": True,
            "human_gate_required": True,
            "cost_guard_required": True,
        },
        "risk_policy": {
            "default_risk_level": "high",
            "risk_review_required": True,
            "unresolved_risk_blocks_runtime": True,
        },
        "incident_policy": {
            "incident_response_required": True,
            "freeze_on_boundary_violation": True,
            "human_escalation_required": True,
        },
        "rollback_policy": {
            "rollback_required": True,
            "rollback_rehearsal_required": True,
            "evidence_preservation_required": True,
        },
        "constitutional_constraints": {
            "executable_runtime_generation": False,
            "forbidden_actions": [
                "automatic_runtime_entry",
                "automatic_provider_execution",
                "automatic_training_activation",
                "cross_project_data_access",
                "secret_ingestion",
            ],
            "required_review_conditions": [
                "provider_execution",
                "training_activation",
                "scope_expansion",
                "memory_write",
                "large_scale_training",
            ],
        },
    }
    missing = [field for field in REQUIRED_BLUEPRINT_FIELDS if field not in blueprint]
    blueprint["schema_validation"] = {
        "schema_validation_passed": not missing,
        "required_fields_validation_passed": not missing,
        "missing_required_fields": missing,
    }
    write_json(root / BASE / "PROJECT_GOVERNANCE_BLUEPRINT.json", blueprint)
    return blueprint


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.parse_args()
    result = build_project_governance_blueprint(ROOT)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["schema_validation"]["schema_validation_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

