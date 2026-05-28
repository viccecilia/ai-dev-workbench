"""Project rollback governance generator for R236."""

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
BLUEPRINT_BASE = Path("runtime") / "project_blueprint"
BASE = Path("runtime") / "project_runtime_governance"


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


def build_project_rollback_governance(root: Path = ROOT) -> dict[str, Any]:
    constitution = read_json(root / BLUEPRINT_BASE / "APPROVED_PROJECT_CONSTITUTION.json", {})
    if not constitution:
        from immutable_constitution_generator import build_approved_project_constitution

        constitution = build_approved_project_constitution(root)
    rollback = constitution.get("rollback_obligations", {})
    result = {
        "schema_version": "project_rollback_governance_v1",
        "round_id": ROUND_ID,
        "phase_id": PHASE_ID,
        "stage_id": STAGE_ID,
        "generated_at": now(),
        "rollback_governance_generated": True,
        "rollback_required": rollback.get("rollback_required", True),
        "rollback_rehearsal_required": rollback.get("rollback_rehearsal_required", True),
        "evidence_preservation_required": rollback.get("evidence_preservation_required", True),
        "rollback_review_required": True,
        "rollback_bypass": False,
        "rollback_plan_required": True,
        "provider_execution_allowed": False,
        "training_activation_allowed": False,
        "uncontrolled_runtime": False,
    }
    write_json(root / BASE / "PROJECT_ROLLBACK_GOVERNANCE.json", result)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.parse_args()
    result = build_project_rollback_governance(ROOT)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["rollback_governance_generated"] and result["rollback_bypass"] is False else 1


if __name__ == "__main__":
    raise SystemExit(main())

