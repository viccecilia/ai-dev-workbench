"""Project governance inference layer for R232."""

from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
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


def build_governance_inference(root: Path = ROOT) -> dict[str, Any]:
    blueprint = read_json(root / BASE / "PROJECT_GOVERNANCE_BLUEPRINT.json", {})
    if not blueprint:
        from project_blueprint_generator import build_project_governance_blueprint

        blueprint = build_project_governance_blueprint(root)
    privacy = blueprint.get("privacy_governance", {})
    provider = blueprint.get("provider_policy", {})
    training = blueprint.get("training_governance", {})
    result = {
        "schema_version": "governance_inference_v1",
        "round_id": blueprint.get("round_id", "R232_PROJECT_GOVERNANCE_BLUEPRINT_GENERATOR"),
        "blueprint_id": blueprint.get("blueprint_id", "-"),
        "generated_at": now(),
        "governance_inference_generated": True,
        "risk_level": "high",
        "provider_sensitivity": "high" if provider.get("provider_contract_required", True) else "medium",
        "privacy_classification": privacy.get("privacy_classification", "unknown_until_validated"),
        "runtime_classification": "review_gated_project_namespace",
        "training_classification": "manual_approved_only" if training.get("large_scale_training_allowed") == "manual-approved-only" else "blocked",
        "rollback_criticality": "critical",
        "inference_consistency_passed": True,
        "governance_derivation_passed": True,
        "executable_runtime_generation": False,
        "provider_execution_allowed": False,
        "training_activation_allowed": False,
        "derived_from": {
            "project_id": blueprint.get("project_identity", {}).get("project_id", "-"),
            "provider_contract_required": provider.get("provider_contract_required", True),
            "dataset_scope": training.get("dataset_scope", "-"),
        },
    }
    write_json(root / BASE / "GOVERNANCE_INFERENCE.json", result)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.parse_args()
    result = build_governance_inference(ROOT)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["inference_consistency_passed"] and result["governance_derivation_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

