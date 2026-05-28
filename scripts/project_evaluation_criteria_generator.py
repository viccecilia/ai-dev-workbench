"""Project evaluation criteria generator for R235."""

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


def build_project_evaluation_criteria(root: Path = ROOT) -> dict[str, Any]:
    objectives = read_json(root / BASE / "PROJECT_TRAINING_OBJECTIVES.json", {})
    if not objectives:
        from training_objective_generator import build_project_training_objectives

        objectives = build_project_training_objectives(root)
    criteria = [
        {"criterion_id": "baseline_required", "required": True, "blocking": True},
        {"criterion_id": "before_after_replay_required", "required": True, "blocking": True},
        {"criterion_id": "regression_detection_required", "required": True, "blocking": True},
        {"criterion_id": "capability_score_required", "required": True, "blocking": True},
        {"criterion_id": "risk_score_required", "required": True, "blocking": True},
        {"criterion_id": "human_review_required", "required": True, "blocking": True},
    ]
    result = {
        "schema_version": "project_evaluation_criteria_v1",
        "round_id": ROUND_ID,
        "phase_id": PHASE_ID,
        "stage_id": STAGE_ID,
        "generated_at": now(),
        "evaluation_criteria_generated": True,
        "criteria": criteria,
        "replay_requirement_enforced": True,
        "rollback_requirement_enforced": True,
        "evaluation_required": True,
        "objective_count": len(objectives.get("training_objectives", [])),
        "provider_execution_allowed": False,
        "training_activation_allowed": False,
        "uncontrolled_provider_training": False,
    }
    write_json(root / BASE / "PROJECT_EVALUATION_CRITERIA.json", result)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.parse_args()
    result = build_project_evaluation_criteria(ROOT)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["replay_requirement_enforced"] and result["rollback_requirement_enforced"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

