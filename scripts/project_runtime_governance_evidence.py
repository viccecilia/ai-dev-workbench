"""Project runtime governance evidence pack for R236."""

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
BASE = Path("runtime") / "project_runtime_governance"


def now() -> str:
    return datetime.now().replace(microsecond=0).isoformat()


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def build_project_runtime_governance_evidence(root: Path = ROOT) -> dict[str, Any]:
    from project_incident_response_generator import build_project_incident_response
    from project_rollback_governance_generator import build_project_rollback_governance
    from project_runtime_policy_generator import build_project_runtime_policy
    from runtime_stop_condition_generator import build_project_stop_conditions

    runtime_policy = build_project_runtime_policy(root)
    stop_conditions = build_project_stop_conditions(root)
    incident = build_project_incident_response(root)
    rollback = build_project_rollback_governance(root)
    failed: list[str] = []
    if runtime_policy.get("runtime_governance_generated") is not True:
        failed.append("runtime governance missing")
    if stop_conditions.get("stop_conditions_generated") is not True:
        failed.append("stop conditions missing")
    if incident.get("incident_response_generated") is not True:
        failed.append("incident response missing")
    if rollback.get("rollback_governance_generated") is not True:
        failed.append("rollback governance missing")
    result = {
        "schema_version": "project_runtime_governance_evidence_v1",
        "round_id": ROUND_ID,
        "phase_id": PHASE_ID,
        "stage_id": STAGE_ID,
        "generated_at": now(),
        "project_runtime_governance_evidence_generated": True,
        "runtime_governance_generated": runtime_policy.get("runtime_governance_generated") is True,
        "rollback_governance_generated": rollback.get("rollback_governance_generated") is True,
        "incident_response_generated": incident.get("incident_response_generated") is True,
        "stop_conditions_generated": stop_conditions.get("stop_conditions_generated") is True,
        "runtime_legality_valid": runtime_policy.get("runtime_legality", {}).get("scope_gate_passed") is True and runtime_policy.get("runtime_legality", {}).get("training_contract_valid") is True,
        "uncontrolled_runtime": False,
        "runtime_allowed": False,
        "automatic_runtime_entry": False,
        "provider_execution_allowed": False,
        "training_activation_allowed": False,
        "stop_for_review": bool(failed),
        "stop_for_review_reasons": failed,
        "runtime_policy": runtime_policy,
        "stop_conditions": stop_conditions,
        "incident_response": incident,
        "rollback_governance": rollback,
    }
    evidence_dir = root / "runtime" / "evidence" / "R236"
    write_json(root / BASE / "PROJECT_RUNTIME_GOVERNANCE_EVIDENCE.json", result)
    write_json(evidence_dir / "PROJECT_RUNTIME_GOVERNANCE_EVIDENCE.json", result)
    summary = "\n".join(
        [
            "# R236 Project Runtime Governance Evidence",
            "",
            f"- runtime_governance_generated: {str(result['runtime_governance_generated']).lower()}",
            f"- rollback_governance_generated: {str(result['rollback_governance_generated']).lower()}",
            f"- incident_response_generated: {str(result['incident_response_generated']).lower()}",
            f"- stop_conditions_generated: {str(result['stop_conditions_generated']).lower()}",
            f"- runtime_legality_valid: {str(result['runtime_legality_valid']).lower()}",
            f"- uncontrolled_runtime: {str(result['uncontrolled_runtime']).lower()}",
            f"- runtime_allowed: {str(result['runtime_allowed']).lower()}",
            f"- provider_execution_allowed: {str(result['provider_execution_allowed']).lower()}",
            f"- training_activation_allowed: {str(result['training_activation_allowed']).lower()}",
        ]
    )
    (root / BASE / "PROJECT_RUNTIME_GOVERNANCE_SUMMARY.md").write_text(summary + "\n", encoding="utf-8")
    (evidence_dir / "PROJECT_RUNTIME_GOVERNANCE_SUMMARY.md").write_text(summary + "\n", encoding="utf-8")
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.parse_args()
    result = build_project_runtime_governance_evidence(ROOT)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["runtime_governance_generated"] and result["uncontrolled_runtime"] is False else 1


if __name__ == "__main__":
    raise SystemExit(main())

