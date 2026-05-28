"""Final project constitution gate for R237."""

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


def check(label: str, passed: bool) -> dict[str, Any]:
    return {"check_id": label, "passed": bool(passed)}


def build_project_constitution_gate(root: Path = ROOT) -> dict[str, Any]:
    freeze = read_json(root / "runtime" / "project_blueprint" / "APPROVED_BLUEPRINT_FREEZE.json")
    constitution = read_json(root / "runtime" / "project_blueprint" / "APPROVED_PROJECT_CONSTITUTION.json")
    scope = read_json(root / "runtime" / "project_scope_privacy" / "PROJECT_SCOPE_PRIVACY_EVIDENCE.json")
    training = read_json(root / "runtime" / "project_training_governance" / "PROJECT_TRAINING_GOVERNANCE_EVIDENCE.json")
    runtime = read_json(root / "runtime" / "project_runtime_governance" / "PROJECT_RUNTIME_GOVERNANCE_EVIDENCE.json")

    checks = [
        check("blueprint_freeze_available", freeze.get("blueprint_freeze_available") is True),
        check("governance_state_locked", freeze.get("governance_state_locked") is True),
        check("constitutional_boundary_locked", freeze.get("constitutional_boundary_locked") is True),
        check("immutable_constitution_generated", constitution.get("immutable_constitution_generated") is True),
        check("privacy_gate_passed", scope.get("project_scope_gate_passed") is True),
        check("forbidden_scope_enforced", scope.get("forbidden_scope_enforced") is True),
        check("provider_policy_generated", training.get("provider_governance_generated") is True),
        check("training_contract_valid", training.get("contract_valid") is True),
        check("runtime_legality_valid", runtime.get("runtime_legality_valid") is True),
        check("rollback_ready", runtime.get("rollback_governance_generated") is True),
        check("incident_response_ready", runtime.get("incident_response_generated") is True),
        check("human_review_required", constitution.get("immutable_constraints", {}).get("approval_requirements", []).count("human_gate_required") > 0),
        check("automatic_runtime_activation_blocked", runtime.get("automatic_runtime_entry") is False),
        check("uncontrolled_provider_execution_blocked", runtime.get("provider_execution_allowed") is False and training.get("provider_execution_allowed") is False),
        check("hidden_governance_bypass_blocked", freeze.get("hidden_blueprint_mutation") is False and constitution.get("hidden_constitutional_mutation") is False),
    ]
    failed = [item["check_id"] for item in checks if not item["passed"]]
    gate_available = not failed
    result = {
        "schema_version": "project_constitution_gate_v1",
        "round_id": ROUND_ID,
        "phase_id": PHASE_ID,
        "stage_id": STAGE_ID,
        "generated_at": now(),
        "constitution_gate_available": gate_available,
        "project_id": scope.get("scope_policy", {}).get("project_id", "unknown"),
        "constitution_id": constitution.get("constitution_id"),
        "blueprint_id": constitution.get("blueprint_id") or freeze.get("blueprint_id"),
        "gate_decision": "reviewable_for_adapter_dry_run_preparation" if gate_available else "blocked",
        "adapter_allowed_for_review": gate_available,
        "dry_run_allowed_for_review": gate_available,
        "controlled_runtime_preparation_reviewable": gate_available,
        "automatic_runtime_activation": False,
        "uncontrolled_provider_execution": False,
        "hidden_governance_bypass": False,
        "runtime_allowed": False,
        "provider_execution_allowed": False,
        "training_activation_allowed": False,
        "checks": checks,
        "failed_checks": failed,
        "stop_for_review": bool(failed),
        "stop_for_review_reasons": failed,
    }
    write_json(root / BASE / "PROJECT_CONSTITUTION_GATE.json", result)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.parse_args()
    result = build_project_constitution_gate(ROOT)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["constitution_gate_available"] and result["automatic_runtime_activation"] is False else 1


if __name__ == "__main__":
    raise SystemExit(main())
