"""Project training governance evidence pack for R235."""

from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
ROUND_ID = "R235_PROJECT_TRAINING_GOVERNANCE_DERIVATION"
PHASE_ID = "PHASE-5"
STAGE_ID = "STAGE-5K"
BASE = Path("runtime") / "project_training_governance"


def now() -> str:
    return datetime.now().replace(microsecond=0).isoformat()


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def build_project_training_governance_evidence(root: Path = ROOT) -> dict[str, Any]:
    from project_evaluation_criteria_generator import build_project_evaluation_criteria
    from project_provider_policy_generator import build_project_provider_policy
    from project_training_governance_contract import build_project_training_governance_contract
    from training_objective_generator import build_project_training_objectives

    objectives = build_project_training_objectives(root)
    evaluation = build_project_evaluation_criteria(root)
    provider = build_project_provider_policy(root)
    contract = build_project_training_governance_contract(root)
    failed = list(dict.fromkeys(contract.get("failed_checks", [])))
    result = {
        "schema_version": "project_training_governance_evidence_v1",
        "round_id": ROUND_ID,
        "phase_id": PHASE_ID,
        "stage_id": STAGE_ID,
        "generated_at": now(),
        "project_training_governance_evidence_generated": True,
        "training_governance_generated": contract.get("training_governance_generated") is True,
        "provider_governance_generated": contract.get("provider_governance_generated") is True,
        "replay_requirement_enforced": contract.get("replay_requirement_enforced") is True,
        "rollback_requirement_enforced": contract.get("rollback_requirement_enforced") is True,
        "contract_valid": contract.get("contract_valid") is True,
        "uncontrolled_provider_training": False,
        "provider_execution_allowed": False,
        "training_activation_allowed": False,
        "stop_for_review": bool(failed),
        "stop_for_review_reasons": failed,
        "training_objectives": objectives,
        "evaluation_criteria": evaluation,
        "provider_policy": provider,
        "training_governance_contract": contract,
    }
    evidence_dir = root / "runtime" / "evidence" / "R235"
    write_json(root / BASE / "PROJECT_TRAINING_GOVERNANCE_EVIDENCE.json", result)
    write_json(evidence_dir / "PROJECT_TRAINING_GOVERNANCE_EVIDENCE.json", result)
    summary = "\n".join(
        [
            "# R235 Project Training Governance Evidence",
            "",
            f"- training_governance_generated: {str(result['training_governance_generated']).lower()}",
            f"- provider_governance_generated: {str(result['provider_governance_generated']).lower()}",
            f"- replay_requirement_enforced: {str(result['replay_requirement_enforced']).lower()}",
            f"- rollback_requirement_enforced: {str(result['rollback_requirement_enforced']).lower()}",
            f"- contract_valid: {str(result['contract_valid']).lower()}",
            f"- uncontrolled_provider_training: {str(result['uncontrolled_provider_training']).lower()}",
            f"- provider_execution_allowed: {str(result['provider_execution_allowed']).lower()}",
            f"- training_activation_allowed: {str(result['training_activation_allowed']).lower()}",
        ]
    )
    (root / BASE / "PROJECT_TRAINING_GOVERNANCE_SUMMARY.md").write_text(summary + "\n", encoding="utf-8")
    (evidence_dir / "PROJECT_TRAINING_GOVERNANCE_SUMMARY.md").write_text(summary + "\n", encoding="utf-8")
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.parse_args()
    result = build_project_training_governance_evidence(ROOT)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["contract_valid"] and result["uncontrolled_provider_training"] is False else 1


if __name__ == "__main__":
    raise SystemExit(main())

