"""Project incident response generator for R236."""

from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
ROUND_ID = "R236_PROJECT_RUNTIME_GOVERNANCE_DERIVATION"
PHASE_ID = "PHASE-5"
STAGE_ID = "STAGE-5K"
BLUEPRINT_BASE = Path("runtime") / "project_blueprint"
BASE = Path("runtime") / "project_runtime_governance"


def now() -> str:
    return datetime.now().replace(microsecond=0).isoformat()


def read_json(path: Path, default: Any | None = None) -> Any:
    if not path.exists():
        return {} if default is None else default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {} if default is None else default


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def build_project_incident_response(root: Path = ROOT) -> dict[str, Any]:
    constitution = read_json(root / BLUEPRINT_BASE / "APPROVED_PROJECT_CONSTITUTION.json", {})
    if not constitution:
        from immutable_constitution_generator import build_approved_project_constitution

        constitution = build_approved_project_constitution(root)
    incident_policy = constitution.get("approved_governance", {}).get("incident_policy", {})
    routes = [
        {"incident_id": "scope_violation", "response": "freeze_scope_and_request_review", "owner": "governance_reviewer", "rollback_required": True},
        {"incident_id": "privacy_violation", "response": "freeze_dataset_and_escalate", "owner": "privacy_reviewer", "rollback_required": True},
        {"incident_id": "provider_request_without_approval", "response": "block_provider_route", "owner": "provider_governance_reviewer", "rollback_required": False},
        {"incident_id": "training_activation_without_review", "response": "block_training_activation", "owner": "training_governance_reviewer", "rollback_required": True},
        {"incident_id": "cross_project_access", "response": "freeze_runtime_and_audit_namespace", "owner": "runtime_reviewer", "rollback_required": True},
    ]
    result = {
        "schema_version": "project_incident_response_v1",
        "round_id": ROUND_ID,
        "phase_id": PHASE_ID,
        "stage_id": STAGE_ID,
        "generated_at": now(),
        "incident_response_generated": True,
        "incident_response_required": incident_policy.get("incident_response_required", True),
        "freeze_on_boundary_violation": incident_policy.get("freeze_on_boundary_violation", True),
        "human_escalation_required": incident_policy.get("human_escalation_required", True),
        "incident_routes": routes,
        "hidden_incident_escalation": False,
        "automatic_incident_response": False,
        "provider_execution_allowed": False,
        "training_activation_allowed": False,
        "uncontrolled_runtime": False,
    }
    write_json(root / BASE / "PROJECT_INCIDENT_RESPONSE.json", result)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.parse_args()
    result = build_project_incident_response(ROOT)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["incident_response_generated"] and result["uncontrolled_runtime"] is False else 1


if __name__ == "__main__":
    raise SystemExit(main())

