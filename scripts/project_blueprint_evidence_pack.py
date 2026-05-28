"""Project blueprint evidence pack builder for R232."""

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


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def build_blueprint_evidence_pack(root: Path = ROOT) -> dict[str, Any]:
    from project_blueprint_generator import REQUIRED_BLUEPRINT_FIELDS, build_project_governance_blueprint
    from project_governance_inference import build_governance_inference
    from constitutional_constraint_generator import build_constitutional_constraints

    blueprint = build_project_governance_blueprint(root)
    inference = build_governance_inference(root)
    constraints = build_constitutional_constraints(root)
    missing = [field for field in REQUIRED_BLUEPRINT_FIELDS if field not in blueprint]
    failed: list[str] = []
    if missing:
        failed.append("blueprint required fields missing")
    if inference.get("governance_derivation_passed") is not True:
        failed.append("governance derivation failed")
    if constraints.get("forbidden_rule_validation_passed") is not True:
        failed.append("forbidden rule validation failed")
    result = {
        "schema_version": "blueprint_evidence_pack_v1",
        "round_id": blueprint.get("round_id", "R232_PROJECT_GOVERNANCE_BLUEPRINT_GENERATOR"),
        "blueprint_id": blueprint.get("blueprint_id", "-"),
        "generated_at": now(),
        "blueprint_evidence_pack_generated": True,
        "blueprint_generation_available": True,
        "governance_inference_available": inference.get("governance_inference_generated") is True,
        "constitutional_constraints_generated": constraints.get("constitutional_constraints_generated") is True,
        "reviewable_blueprint_supported": True,
        "freezeable_blueprint_supported": True,
        "evidence_completeness_passed": not failed,
        "failed_checks": failed,
        "executable_runtime_generation": False,
        "provider_execution_allowed": False,
        "training_activation_allowed": False,
        "automatic_runtime_entry": False,
        "blueprint_source": {
            "source_type": "PROJECT_DESCRIPTION.md or default sample",
            "source_description_digest": blueprint.get("source_description_digest", "-"),
        },
        "blueprint": blueprint,
        "governance_inference": inference,
        "constitutional_constraints": constraints,
        "review_requirements": constraints.get("required_review_conditions", []),
    }
    write_json(root / BASE / "BLUEPRINT_EVIDENCE_PACK.json", result)
    evidence_dir = root / "runtime" / "evidence" / "R232"
    write_json(evidence_dir / "BLUEPRINT_EVIDENCE_PACK.json", result)
    summary = "\n".join(
        [
            "# R232 Governance Summary",
            "",
            f"- blueprint_generation_available: {str(result['blueprint_generation_available']).lower()}",
            f"- governance_inference_available: {str(result['governance_inference_available']).lower()}",
            f"- constitutional_constraints_generated: {str(result['constitutional_constraints_generated']).lower()}",
            f"- evidence_completeness_passed: {str(result['evidence_completeness_passed']).lower()}",
            f"- reviewable_blueprint_supported: {str(result['reviewable_blueprint_supported']).lower()}",
            f"- freezeable_blueprint_supported: {str(result['freezeable_blueprint_supported']).lower()}",
            f"- executable_runtime_generation: {str(result['executable_runtime_generation']).lower()}",
            f"- provider_execution_allowed: {str(result['provider_execution_allowed']).lower()}",
            f"- training_activation_allowed: {str(result['training_activation_allowed']).lower()}",
        ]
    )
    (root / BASE / "GOVERNANCE_SUMMARY.md").write_text(summary + "\n", encoding="utf-8")
    (evidence_dir / "GOVERNANCE_SUMMARY.md").write_text(summary + "\n", encoding="utf-8")
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.parse_args()
    result = build_blueprint_evidence_pack(ROOT)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["evidence_completeness_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

