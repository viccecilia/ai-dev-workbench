"""Project scope and privacy evidence pack for R234."""

from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
ROUND_ID = "R234_PROJECT_SCOPE_AND_PRIVACY_DERIVATION"
PHASE_ID = "PHASE-5"
STAGE_ID = "STAGE-5K"
BASE = Path("runtime") / "project_scope_privacy"


def now() -> str:
    return datetime.now().replace(microsecond=0).isoformat()


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def build_project_scope_privacy_evidence(root: Path = ROOT) -> dict[str, Any]:
    from dataset_boundary_generator import build_dataset_boundary_policy
    from project_privacy_classifier import build_project_privacy_classification
    from project_scope_derivation import build_project_scope_policy
    from project_scope_gate_generator import build_project_scope_gate

    scope = build_project_scope_policy(root)
    privacy = build_project_privacy_classification(root)
    dataset = build_dataset_boundary_policy(root)
    gate = build_project_scope_gate(root)
    failed = list(dict.fromkeys(gate.get("failed_checks", [])))
    result = {
        "schema_version": "project_scope_privacy_evidence_v1",
        "round_id": ROUND_ID,
        "phase_id": PHASE_ID,
        "stage_id": STAGE_ID,
        "generated_at": now(),
        "project_scope_privacy_evidence_generated": True,
        "scope_governance_generated": scope.get("scope_governance_generated") is True,
        "privacy_governance_generated": privacy.get("privacy_governance_generated") is True,
        "dataset_boundary_generated": dataset.get("dataset_boundary_generated") is True,
        "project_scope_gate_passed": gate.get("project_scope_gate_passed") is True,
        "forbidden_scope_enforced": scope.get("forbidden_scope_enforced") is True,
        "hidden_dataset_ingestion": False,
        "provider_execution_allowed": False,
        "training_activation_allowed": False,
        "automatic_runtime_entry": False,
        "stop_for_review": bool(failed),
        "stop_for_review_reasons": failed,
        "scope_policy": scope,
        "privacy_classification": privacy,
        "dataset_boundary_policy": dataset,
        "project_scope_gate": gate,
    }
    evidence_dir = root / "runtime" / "evidence" / "R234"
    write_json(root / BASE / "PROJECT_SCOPE_PRIVACY_EVIDENCE.json", result)
    write_json(evidence_dir / "PROJECT_SCOPE_PRIVACY_EVIDENCE.json", result)
    summary = "\n".join(
        [
            "# R234 Project Scope Privacy Evidence",
            "",
            f"- scope_governance_generated: {str(result['scope_governance_generated']).lower()}",
            f"- privacy_governance_generated: {str(result['privacy_governance_generated']).lower()}",
            f"- dataset_boundary_generated: {str(result['dataset_boundary_generated']).lower()}",
            f"- project_scope_gate_passed: {str(result['project_scope_gate_passed']).lower()}",
            f"- forbidden_scope_enforced: {str(result['forbidden_scope_enforced']).lower()}",
            f"- hidden_dataset_ingestion: {str(result['hidden_dataset_ingestion']).lower()}",
            f"- provider_execution_allowed: {str(result['provider_execution_allowed']).lower()}",
            f"- training_activation_allowed: {str(result['training_activation_allowed']).lower()}",
        ]
    )
    (root / BASE / "PROJECT_SCOPE_PRIVACY_SUMMARY.md").write_text(summary + "\n", encoding="utf-8")
    (evidence_dir / "PROJECT_SCOPE_PRIVACY_SUMMARY.md").write_text(summary + "\n", encoding="utf-8")
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.parse_args()
    result = build_project_scope_privacy_evidence(ROOT)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["project_scope_gate_passed"] and result["hidden_dataset_ingestion"] is False else 1


if __name__ == "__main__":
    raise SystemExit(main())

