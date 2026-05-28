"""Project provider policy generator for R235."""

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


def build_project_provider_policy(root: Path = ROOT) -> dict[str, Any]:
    constitution = read_json(root / BLUEPRINT_BASE / "APPROVED_PROJECT_CONSTITUTION.json", {})
    if not constitution:
        from immutable_constitution_generator import build_approved_project_constitution

        constitution = build_approved_project_constitution(root)
    provider = constitution.get("provider_restrictions", {})
    result = {
        "schema_version": "project_provider_policy_v1",
        "round_id": ROUND_ID,
        "phase_id": PHASE_ID,
        "stage_id": STAGE_ID,
        "generated_at": now(),
        "provider_governance_generated": True,
        "provider_execution_allowed": False,
        "provider_contract_required": provider.get("provider_contract_required", True),
        "human_gate_required": provider.get("human_gate_required", True),
        "cost_guard_required": provider.get("cost_guard_required", True),
        "budget_policy": {
            "budget_required": True,
            "budget_expansion_requires_review": True,
            "rate_limit_required": True,
            "quota_tracking_required": True,
        },
        "allowed_provider_mode": "mock_or_manual_approved_only",
        "uncontrolled_provider_training": False,
        "training_activation_allowed": False,
    }
    write_json(root / BASE / "PROJECT_PROVIDER_POLICY.json", result)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.parse_args()
    result = build_project_provider_policy(ROOT)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["provider_governance_generated"] and result["uncontrolled_provider_training"] is False else 1


if __name__ == "__main__":
    raise SystemExit(main())

