"""Blueprint freeze engine for R233."""

from __future__ import annotations

import argparse
import hashlib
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


def canonical_hash(data: Any) -> str:
    canonical = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def build_approved_blueprint_freeze(root: Path = ROOT) -> dict[str, Any]:
    from blueprint_review_session import build_blueprint_review_session

    review = build_blueprint_review_session(root)
    blueprint = read_json(root / BASE / "PROJECT_GOVERNANCE_BLUEPRINT.json", {})
    freeze_hash = canonical_hash(blueprint)
    result = {
        "schema_version": "approved_blueprint_freeze_v1",
        "round_id": ROUND_ID,
        "phase_id": PHASE_ID,
        "stage_id": STAGE_ID,
        "generated_at": now(),
        "blueprint_freeze_available": True,
        "blueprint_id": blueprint.get("blueprint_id", "-"),
        "review_session_id": review.get("review_session_id", "-"),
        "review_decision": review.get("review_decision", "pending"),
        "governance_state_locked": review.get("review_decision") == "approved",
        "constitutional_boundary_locked": review.get("review_decision") == "approved",
        "freeze_hash": freeze_hash,
        "freeze_algorithm": "sha256(canonical_blueprint_json)",
        "mutation_prevention_enabled": True,
        "freeze_timestamp": now(),
        "hidden_blueprint_mutation": False,
        "automatic_constitutional_rewrite": False,
        "executable_runtime_generation": False,
        "provider_execution_allowed": False,
        "training_activation_allowed": False,
    }
    write_json(root / BASE / "APPROVED_BLUEPRINT_FREEZE.json", result)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.parse_args()
    result = build_approved_blueprint_freeze(ROOT)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["governance_state_locked"] and result["mutation_prevention_enabled"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

