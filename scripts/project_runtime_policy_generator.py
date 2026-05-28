"""Project runtime policy generator for R236."""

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


def load_constitution(root: Path) -> dict[str, Any]:
    constitution = read_json(root / BLUEPRINT_BASE / "APPROVED_PROJECT_CONSTITUTION.json", {})
    if constitution:
        return constitution
    from immutable_constitution_generator import build_approved_project_constitution

    return build_approved_project_constitution(root)


def build_project_runtime_policy(root: Path = ROOT) -> dict[str, Any]:
    constitution = load_constitution(root)
    approved = constitution.get("approved_governance", {})
    runtime = approved.get("runtime_governance", {})
    scope = read_json(root / "runtime" / "project_scope_privacy" / "PROJECT_SCOPE_PRIVACY_EVIDENCE.json", {})
    training = read_json(root / "runtime" / "project_training_governance" / "PROJECT_TRAINING_GOVERNANCE_EVIDENCE.json", {})
    result = {
        "schema_version": "project_runtime_policy_v1",
        "round_id": ROUND_ID,
        "phase_id": PHASE_ID,
        "stage_id": STAGE_ID,
        "generated_at": now(),
        "runtime_governance_generated": True,
        "constitution_id": constitution.get("constitution_id", "-"),
        "runtime_boundary": runtime.get("runtime_boundary", "project_namespace_only"),
        "review_required": runtime.get("review_required", True),
        "replay_required": runtime.get("replay_required", True),
        "rollback_required": runtime.get("rollback_required", True),
        "runtime_legality": {
            "scope_gate_required": True,
            "scope_gate_passed": scope.get("project_scope_gate_passed", False),
            "training_contract_required": True,
            "training_contract_valid": training.get("contract_valid", False),
            "human_gate_required": True,
        },
        "runtime_allowed": False,
        "automatic_runtime_entry": False,
        "cross_project_access": False,
        "provider_execution_allowed": False,
        "training_activation_allowed": False,
        "uncontrolled_runtime": False,
    }
    write_json(root / BASE / "PROJECT_RUNTIME_POLICY.json", result)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.parse_args()
    result = build_project_runtime_policy(ROOT)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["runtime_governance_generated"] and result["uncontrolled_runtime"] is False else 1


if __name__ == "__main__":
    raise SystemExit(main())

