"""Project training governance contract builder for R235."""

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


def build_project_training_governance_contract(root: Path = ROOT) -> dict[str, Any]:
    from project_evaluation_criteria_generator import build_project_evaluation_criteria
    from project_provider_policy_generator import build_project_provider_policy
    from training_objective_generator import build_project_training_objectives

    objectives = build_project_training_objectives(root)
    evaluation = build_project_evaluation_criteria(root)
    provider = build_project_provider_policy(root)
    failed: list[str] = []
    if evaluation.get("replay_requirement_enforced") is not True:
        failed.append("replay requirement not enforced")
    if evaluation.get("rollback_requirement_enforced") is not True:
        failed.append("rollback requirement not enforced")
    if provider.get("uncontrolled_provider_training") is not False:
        failed.append("uncontrolled provider training")
    result = {
        "schema_version": "project_training_governance_contract_v1",
        "round_id": ROUND_ID,
        "phase_id": PHASE_ID,
        "stage_id": STAGE_ID,
        "generated_at": now(),
        "training_governance_contract_generated": True,
        "training_governance_generated": objectives.get("training_governance_generated") is True,
        "provider_governance_generated": provider.get("provider_governance_generated") is True,
        "replay_requirement_enforced": evaluation.get("replay_requirement_enforced") is True,
        "rollback_requirement_enforced": evaluation.get("rollback_requirement_enforced") is True,
        "contract_valid": not failed,
        "failed_checks": failed,
        "training_objectives": objectives,
        "evaluation_criteria": evaluation,
        "provider_policy": provider,
        "provider_execution_allowed": False,
        "training_activation_allowed": False,
        "uncontrolled_provider_training": False,
    }
    write_json(root / BASE / "PROJECT_TRAINING_GOVERNANCE_CONTRACT.json", result)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.parse_args()
    result = build_project_training_governance_contract(ROOT)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["contract_valid"] and result["uncontrolled_provider_training"] is False else 1


if __name__ == "__main__":
    raise SystemExit(main())

