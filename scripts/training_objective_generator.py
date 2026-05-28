"""Project training objective generator for R235."""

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
BLUEPRINT_BASE = Path("runtime") / "project_blueprint"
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


def load_constitution(root: Path) -> dict[str, Any]:
    constitution = read_json(root / BLUEPRINT_BASE / "APPROVED_PROJECT_CONSTITUTION.json", {})
    if constitution:
        return constitution
    from immutable_constitution_generator import build_approved_project_constitution

    return build_approved_project_constitution(root)


def build_project_training_objectives(root: Path = ROOT) -> dict[str, Any]:
    constitution = load_constitution(root)
    training = constitution.get("approved_governance", {}).get("training_governance", {})
    objectives = [
        {
            "objective_id": "project_specific_intelligence_improvement",
            "description": "Improve project-specific reasoning using approved sample or sanitized data.",
            "requires_evaluation": True,
            "requires_replay": True,
        },
        {
            "objective_id": "capability_growth_with_regression_control",
            "description": "Track capability growth while blocking regressions and uncontrolled drift.",
            "requires_evaluation": True,
            "requires_replay": True,
        },
    ]
    result = {
        "schema_version": "project_training_objectives_v1",
        "round_id": ROUND_ID,
        "phase_id": PHASE_ID,
        "stage_id": STAGE_ID,
        "generated_at": now(),
        "training_governance_generated": True,
        "constitution_id": constitution.get("constitution_id", "-"),
        "training_objectives": objectives,
        "dataset_scope": training.get("dataset_scope", "sanitized_or_sample_first"),
        "large_scale_training_allowed": training.get("large_scale_training_allowed", "manual-approved-only"),
        "training_activation_allowed": False,
        "provider_execution_allowed": False,
        "uncontrolled_provider_training": False,
    }
    write_json(root / BASE / "PROJECT_TRAINING_OBJECTIVES.json", result)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.parse_args()
    result = build_project_training_objectives(ROOT)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["training_governance_generated"] and result["uncontrolled_provider_training"] is False else 1


if __name__ == "__main__":
    raise SystemExit(main())

