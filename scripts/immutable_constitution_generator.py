"""Immutable project constitution generator for R233."""

from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
ROUND_ID = "R233_BLUEPRINT_REVIEW_AND_FREEZE"
PHASE_ID = "PHASE-5"
STAGE_ID = "STAGE-5K"
BASE = Path("runtime") / "project_blueprint"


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


def build_approved_project_constitution(root: Path = ROOT) -> dict[str, Any]:
    from blueprint_freeze_engine import build_approved_blueprint_freeze

    freeze = build_approved_blueprint_freeze(root)
    blueprint = read_json(root / BASE / "PROJECT_GOVERNANCE_BLUEPRINT.json", {})
    constraints = read_json(root / BASE / "CONSTITUTIONAL_CONSTRAINTS.json", {})
    result = {
        "schema_version": "approved_project_constitution_v1",
        "round_id": ROUND_ID,
        "phase_id": PHASE_ID,
        "stage_id": STAGE_ID,
        "generated_at": now(),
        "immutable_constitution_generated": True,
        "constitution_id": f"CONSTITUTION-{blueprint.get('blueprint_id', 'UNKNOWN')}",
        "blueprint_id": blueprint.get("blueprint_id", "-"),
        "freeze_hash": freeze.get("freeze_hash", "-"),
        "constitution_status": "approved_frozen",
        "approved_governance": {
            "runtime_governance": blueprint.get("runtime_governance", {}),
            "training_governance": blueprint.get("training_governance", {}),
            "privacy_governance": blueprint.get("privacy_governance", {}),
            "risk_policy": blueprint.get("risk_policy", {}),
            "incident_policy": blueprint.get("incident_policy", {}),
        },
        "immutable_constraints": constraints or blueprint.get("constitutional_constraints", {}),
        "provider_restrictions": blueprint.get("provider_policy", {}),
        "runtime_restrictions": {
            "automatic_runtime_entry": False,
            "cross_project_access": False,
            "executable_runtime_generation": False,
            "runtime_boundary": blueprint.get("runtime_governance", {}).get("runtime_boundary", "project_namespace_only"),
        },
        "rollback_obligations": blueprint.get("rollback_policy", {}),
        "hidden_blueprint_mutation": False,
        "hidden_constitutional_mutation": False,
        "automatic_constitutional_rewrite": False,
        "provider_execution_allowed": False,
        "training_activation_allowed": False,
    }
    write_json(root / BASE / "APPROVED_PROJECT_CONSTITUTION.json", result)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.parse_args()
    result = build_approved_project_constitution(ROOT)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["immutable_constitution_generated"] and result["constitution_status"] == "approved_frozen" else 1


if __name__ == "__main__":
    raise SystemExit(main())

