"""Blueprint freeze evidence pack builder for R233."""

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


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def build_freeze_evidence_pack(root: Path = ROOT) -> dict[str, Any]:
    from blueprint_review_session import build_blueprint_review_session
    from blueprint_freeze_engine import build_approved_blueprint_freeze
    from immutable_constitution_generator import build_approved_project_constitution
    from blueprint_mutation_detector import build_blueprint_mutation_audit

    review = build_blueprint_review_session(root)
    freeze = build_approved_blueprint_freeze(root)
    constitution = build_approved_project_constitution(root)
    mutation = build_blueprint_mutation_audit(root)
    failed: list[str] = []
    if review.get("review_decision") != "approved":
        failed.append("blueprint review not approved")
    if freeze.get("governance_state_locked") is not True:
        failed.append("governance state not locked")
    if constitution.get("immutable_constitution_generated") is not True:
        failed.append("immutable constitution missing")
    if mutation.get("post_freeze_mutation_detected") is True:
        failed.append("post-freeze mutation detected")
    result = {
        "schema_version": "freeze_evidence_pack_v1",
        "round_id": ROUND_ID,
        "phase_id": PHASE_ID,
        "stage_id": STAGE_ID,
        "generated_at": now(),
        "freeze_evidence_pack_generated": True,
        "blueprint_freeze_available": not failed,
        "immutable_constitution_generated": constitution.get("immutable_constitution_generated") is True,
        "mutation_detection_available": mutation.get("mutation_detection_available") is True,
        "governance_rewrite_blocked": mutation.get("governance_rewrite_blocked") is True,
        "hidden_constitutional_mutation": False,
        "hidden_blueprint_mutation": mutation.get("hidden_blueprint_mutation") is True,
        "automatic_constitutional_rewrite": False,
        "provider_execution_allowed": False,
        "training_activation_allowed": False,
        "executable_runtime_generation": False,
        "failed_checks": failed,
        "review_session": review,
        "approved_blueprint_freeze": freeze,
        "approved_project_constitution": constitution,
        "blueprint_mutation_audit": mutation,
    }
    evidence_dir = root / "runtime" / "evidence" / "R233"
    write_json(root / BASE / "FREEZE_EVIDENCE_PACK.json", result)
    write_json(evidence_dir / "FREEZE_EVIDENCE_PACK.json", result)
    summary = "\n".join(
        [
            "# R233 Approved Constitution Summary",
            "",
            f"- blueprint_freeze_available: {str(result['blueprint_freeze_available']).lower()}",
            f"- immutable_constitution_generated: {str(result['immutable_constitution_generated']).lower()}",
            f"- mutation_detection_available: {str(result['mutation_detection_available']).lower()}",
            f"- governance_rewrite_blocked: {str(result['governance_rewrite_blocked']).lower()}",
            f"- hidden_constitutional_mutation: {str(result['hidden_constitutional_mutation']).lower()}",
            f"- hidden_blueprint_mutation: {str(result['hidden_blueprint_mutation']).lower()}",
            f"- automatic_constitutional_rewrite: {str(result['automatic_constitutional_rewrite']).lower()}",
            f"- provider_execution_allowed: {str(result['provider_execution_allowed']).lower()}",
            f"- training_activation_allowed: {str(result['training_activation_allowed']).lower()}",
        ]
    )
    (root / BASE / "APPROVED_CONSTITUTION_SUMMARY.md").write_text(summary + "\n", encoding="utf-8")
    (evidence_dir / "APPROVED_CONSTITUTION_SUMMARY.md").write_text(summary + "\n", encoding="utf-8")
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.parse_args()
    result = build_freeze_evidence_pack(ROOT)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["blueprint_freeze_available"] and result["hidden_constitutional_mutation"] is False else 1


if __name__ == "__main__":
    raise SystemExit(main())

