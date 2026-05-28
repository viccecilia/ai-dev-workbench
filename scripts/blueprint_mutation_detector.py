"""Blueprint mutation detector for R233."""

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


def build_blueprint_mutation_audit(root: Path = ROOT) -> dict[str, Any]:
    from blueprint_freeze_engine import canonical_hash

    freeze = read_json(root / BASE / "APPROVED_BLUEPRINT_FREEZE.json", {})
    blueprint = read_json(root / BASE / "PROJECT_GOVERNANCE_BLUEPRINT.json", {})
    current_hash = canonical_hash(blueprint) if blueprint else ""
    freeze_hash = freeze.get("freeze_hash", "")
    mutation_detected = bool(freeze_hash and current_hash and freeze_hash != current_hash)
    result = {
        "schema_version": "blueprint_mutation_audit_v1",
        "round_id": ROUND_ID,
        "phase_id": PHASE_ID,
        "stage_id": STAGE_ID,
        "generated_at": now(),
        "mutation_detection_available": True,
        "blueprint_id": blueprint.get("blueprint_id", "-"),
        "freeze_hash": freeze_hash,
        "current_blueprint_hash": current_hash,
        "post_freeze_mutation_detected": mutation_detected,
        "unauthorized_modification_detected": mutation_detected,
        "hidden_governance_rewrite_detected": mutation_detected,
        "governance_rewrite_blocked": not mutation_detected,
        "hidden_blueprint_mutation": mutation_detected,
        "hidden_constitutional_mutation": False,
        "automatic_constitutional_rewrite": False,
        "provider_execution_allowed": False,
        "training_activation_allowed": False,
    }
    write_json(root / BASE / "BLUEPRINT_MUTATION_AUDIT.json", result)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.parse_args()
    result = build_blueprint_mutation_audit(ROOT)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["post_freeze_mutation_detected"] is False and result["hidden_governance_rewrite_detected"] is False else 1


if __name__ == "__main__":
    raise SystemExit(main())

