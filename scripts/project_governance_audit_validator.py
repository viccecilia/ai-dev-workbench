"""Governance audit validator for R237."""

from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
ROUND_ID = "R237_PROJECT_CONSTITUTION_GATE"
PHASE_ID = "PHASE-5"
STAGE_ID = "STAGE-5K"
BASE = Path("runtime") / "project_constitution_gate"


def now() -> str:
    return datetime.now().replace(microsecond=0).isoformat()


def read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def build_project_governance_audit(root: Path = ROOT) -> dict[str, Any]:
    constitution = read_json(root / "runtime" / "project_blueprint" / "APPROVED_PROJECT_CONSTITUTION.json")
    scope = read_json(root / "runtime" / "project_scope_privacy" / "PROJECT_SCOPE_PRIVACY_EVIDENCE.json")
    training = read_json(root / "runtime" / "project_training_governance" / "PROJECT_TRAINING_GOVERNANCE_EVIDENCE.json")
    runtime = read_json(root / "runtime" / "project_runtime_governance" / "PROJECT_RUNTIME_GOVERNANCE_EVIDENCE.json")
    gate = read_json(root / BASE / "PROJECT_CONSTITUTION_GATE.json")

    required_sections = {
        "approved_constitution": constitution.get("immutable_constitution_generated") is True,
        "scope_privacy": scope.get("project_scope_privacy_evidence_generated") is True,
        "training_governance": training.get("project_training_governance_evidence_generated") is True,
        "runtime_governance": runtime.get("project_runtime_governance_evidence_generated") is True,
        "constitution_gate": gate.get("constitution_gate_available") is True,
    }
    failed = [key for key, passed in required_sections.items() if not passed]
    result = {
        "schema_version": "project_governance_audit_v1",
        "round_id": ROUND_ID,
        "phase_id": PHASE_ID,
        "stage_id": STAGE_ID,
        "generated_at": now(),
        "governance_audit_complete": not failed,
        "governance_completeness": required_sections,
        "constitutional_consistency": constitution.get("hidden_constitutional_mutation") is False and gate.get("hidden_governance_bypass") is False,
        "replay_readiness": training.get("replay_requirement_enforced") is True,
        "audit_readiness": runtime.get("project_runtime_governance_evidence_generated") is True and scope.get("project_scope_gate_passed") is True,
        "failed_checks": failed,
        "automatic_runtime_activation": False,
        "uncontrolled_provider_execution": False,
        "hidden_governance_bypass": False,
        "provider_execution_allowed": False,
        "training_activation_allowed": False,
    }
    write_json(root / BASE / "PROJECT_GOVERNANCE_AUDIT_VALIDATION.json", result)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.parse_args()
    result = build_project_governance_audit(ROOT)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["governance_audit_complete"] and result["hidden_governance_bypass"] is False else 1


if __name__ == "__main__":
    raise SystemExit(main())
