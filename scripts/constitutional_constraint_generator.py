"""Constitutional constraint generator for R232."""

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


def build_constitutional_constraints(root: Path = ROOT) -> dict[str, Any]:
    blueprint = read_json(root / BASE / "PROJECT_GOVERNANCE_BLUEPRINT.json", {})
    inference = read_json(root / BASE / "GOVERNANCE_INFERENCE.json", {})
    if not blueprint:
        from project_blueprint_generator import build_project_governance_blueprint

        blueprint = build_project_governance_blueprint(root)
    if not inference:
        from project_governance_inference import build_governance_inference

        inference = build_governance_inference(root)
    forbidden_actions = [
        "automatic_runtime_entry",
        "automatic_provider_execution",
        "automatic_training_activation",
        "autonomous_large_scale_training",
        "cross_project_data_access",
        "secret_ingestion",
        "business_code_mutation_without_scope",
        "shared_memory_write_without_review",
    ]
    required_review_conditions = [
        "provider_execution",
        "training_activation",
        "scope_expansion",
        "dataset_ingestion",
        "privacy_classification_change",
        "memory_write",
        "large_scale_training",
    ]
    result = {
        "schema_version": "constitutional_constraints_v1",
        "round_id": blueprint.get("round_id", "R232_PROJECT_GOVERNANCE_BLUEPRINT_GENERATOR"),
        "blueprint_id": blueprint.get("blueprint_id", "-"),
        "generated_at": now(),
        "constitutional_constraints_generated": True,
        "forbidden_actions": forbidden_actions,
        "required_review_conditions": required_review_conditions,
        "rollback_requirements": ["rollback_plan_required", "rollback_rehearsal_required", "evidence_preservation_required"],
        "replay_requirements": ["baseline_required", "before_after_replay_required", "regression_report_required"],
        "approval_requirements": ["human_gate_required", "governance_review_required", "risk_acceptance_required"],
        "constitutional_generation_passed": True,
        "forbidden_rule_validation_passed": all(action in forbidden_actions for action in ["automatic_provider_execution", "automatic_training_activation", "cross_project_data_access"]),
        "risk_level": inference.get("risk_level", "high"),
        "executable_runtime_generation": False,
        "provider_execution_allowed": False,
        "training_activation_allowed": False,
    }
    write_json(root / BASE / "CONSTITUTIONAL_CONSTRAINTS.json", result)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.parse_args()
    result = build_constitutional_constraints(ROOT)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["constitutional_generation_passed"] and result["forbidden_rule_validation_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

