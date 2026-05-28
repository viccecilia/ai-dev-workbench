"""Project privacy classification engine for R234."""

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
BLUEPRINT_BASE = Path("runtime") / "project_blueprint"
BASE = Path("runtime") / "project_scope_privacy"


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


def build_project_privacy_classification(root: Path = ROOT) -> dict[str, Any]:
    constitution = read_json(root / BLUEPRINT_BASE / "APPROVED_PROJECT_CONSTITUTION.json", {})
    if not constitution:
        from immutable_constitution_generator import build_approved_project_constitution

        constitution = build_approved_project_constitution(root)
    privacy = constitution.get("approved_governance", {}).get("privacy_governance", {})
    raw_classification = privacy.get("privacy_classification", "unknown_until_validated")
    classification = "restricted" if raw_classification == "unknown_until_validated" else raw_classification
    allowed_values = ["public", "internal", "sensitive", "restricted"]
    if classification not in allowed_values:
        classification = "restricted"
    result = {
        "schema_version": "project_privacy_classification_v1",
        "round_id": ROUND_ID,
        "phase_id": PHASE_ID,
        "stage_id": STAGE_ID,
        "generated_at": now(),
        "privacy_governance_generated": True,
        "privacy_classification": classification,
        "classification_options": allowed_values,
        "classification_reason": "Unknown or unvalidated customer data is restricted by default.",
        "pii_allowed": privacy.get("pii_allowed", False),
        "secrets_allowed": privacy.get("secrets_allowed", False),
        "privacy_review_required": True,
        "privacy_gate_required": True,
        "privacy_classification_valid": True,
        "hidden_dataset_ingestion": False,
        "provider_execution_allowed": False,
        "training_activation_allowed": False,
    }
    write_json(root / BASE / "PROJECT_PRIVACY_CLASSIFICATION.json", result)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.parse_args()
    result = build_project_privacy_classification(ROOT)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["privacy_classification_valid"] and result["hidden_dataset_ingestion"] is False else 1


if __name__ == "__main__":
    raise SystemExit(main())

