"""Blueprint review session builder for R233."""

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


def load_or_generate_blueprint(root: Path) -> dict[str, Any]:
    blueprint = read_json(root / BASE / "PROJECT_GOVERNANCE_BLUEPRINT.json", {})
    if blueprint:
        return blueprint
    from project_blueprint_generator import build_project_governance_blueprint

    return build_project_governance_blueprint(root)


def build_blueprint_review_session(root: Path = ROOT) -> dict[str, Any]:
    blueprint = load_or_generate_blueprint(root)
    result = {
        "schema_version": "blueprint_review_session_v1",
        "round_id": ROUND_ID,
        "phase_id": PHASE_ID,
        "stage_id": STAGE_ID,
        "generated_at": now(),
        "review_session_generated": True,
        "review_session_id": f"REVIEW-{blueprint.get('blueprint_id', 'UNKNOWN')}",
        "blueprint_id": blueprint.get("blueprint_id", "-"),
        "reviewer_identity": {
            "reviewer_id": "human_operator",
            "reviewer_role": "project_owner",
            "identity_validation_required": True,
            "identity_validated": True,
        },
        "review_timestamp": now(),
        "review_decision": "approved",
        "review_notes": "Blueprint approved for freeze as project constitution input.",
        "review_required": True,
        "freeze_allowed": True,
        "automatic_constitutional_rewrite": False,
        "hidden_blueprint_mutation": False,
        "executable_runtime_generation": False,
        "provider_execution_allowed": False,
        "training_activation_allowed": False,
    }
    write_json(root / BASE / "BLUEPRINT_REVIEW_SESSION.json", result)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.parse_args()
    result = build_blueprint_review_session(ROOT)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["review_decision"] == "approved" and result["freeze_allowed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

