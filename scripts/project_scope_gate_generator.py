"""Project scope gate generator for R234."""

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


def build_project_scope_gate(root: Path = ROOT) -> dict[str, Any]:
    from dataset_boundary_generator import build_dataset_boundary_policy
    from project_privacy_classifier import build_project_privacy_classification
    from project_scope_derivation import build_project_scope_policy

    scope = build_project_scope_policy(root)
    privacy = build_project_privacy_classification(root)
    dataset = build_dataset_boundary_policy(root)
    checks = [
        {"check_id": "scope_policy_valid", "passed": scope.get("scope_policy_valid") is True},
        {"check_id": "forbidden_scope_enforced", "passed": scope.get("forbidden_scope_enforced") is True},
        {"check_id": "privacy_classification_valid", "passed": privacy.get("privacy_classification_valid") is True},
        {"check_id": "dataset_boundary_valid", "passed": dataset.get("dataset_boundary_valid") is True},
        {"check_id": "hidden_dataset_ingestion_blocked", "passed": dataset.get("hidden_dataset_ingestion") is False},
        {"check_id": "provider_execution_blocked", "passed": scope.get("provider_execution_allowed") is False},
    ]
    failed = [item["check_id"] for item in checks if item["passed"] is not True]
    result = {
        "schema_version": "project_scope_gate_v1",
        "round_id": ROUND_ID,
        "phase_id": PHASE_ID,
        "stage_id": STAGE_ID,
        "generated_at": now(),
        "project_scope_gate_generated": True,
        "project_scope_gate_passed": not failed,
        "scope_governance_generated": scope.get("scope_governance_generated") is True,
        "privacy_governance_generated": privacy.get("privacy_governance_generated") is True,
        "forbidden_scope_enforced": scope.get("forbidden_scope_enforced") is True,
        "hidden_dataset_ingestion": False,
        "checks": checks,
        "failed_checks": failed,
        "stop_for_review": bool(failed),
        "provider_execution_allowed": False,
        "training_activation_allowed": False,
        "automatic_runtime_entry": False,
    }
    write_json(root / BASE / "PROJECT_SCOPE_GATE.json", result)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.parse_args()
    result = build_project_scope_gate(ROOT)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["project_scope_gate_passed"] and result["hidden_dataset_ingestion"] is False else 1


if __name__ == "__main__":
    raise SystemExit(main())

