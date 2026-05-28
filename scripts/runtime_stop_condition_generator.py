"""Runtime stop condition generator for R236."""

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
BASE = Path("runtime") / "project_runtime_governance"


def now() -> str:
    return datetime.now().replace(microsecond=0).isoformat()


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def build_project_stop_conditions(root: Path = ROOT) -> dict[str, Any]:
    conditions = [
        {"condition_id": "scope_gate_failed", "severity": "critical", "action": "stop_for_review", "review_required": True},
        {"condition_id": "privacy_violation_detected", "severity": "critical", "action": "freeze_scope", "review_required": True},
        {"condition_id": "hidden_dataset_ingestion_detected", "severity": "critical", "action": "freeze_and_audit", "review_required": True},
        {"condition_id": "provider_execution_requested", "severity": "critical", "action": "block_provider_execution", "review_required": True},
        {"condition_id": "training_activation_requested", "severity": "critical", "action": "block_training_activation", "review_required": True},
        {"condition_id": "cross_project_access_detected", "severity": "critical", "action": "freeze_runtime", "review_required": True},
        {"condition_id": "rollback_unavailable", "severity": "critical", "action": "stop_runtime_entry", "review_required": True},
    ]
    result = {
        "schema_version": "project_stop_conditions_v1",
        "round_id": ROUND_ID,
        "phase_id": PHASE_ID,
        "stage_id": STAGE_ID,
        "generated_at": now(),
        "stop_conditions_generated": True,
        "stop_conditions": conditions,
        "stop_conditions_enforced": True,
        "automatic_runtime_entry": False,
        "provider_execution_allowed": False,
        "training_activation_allowed": False,
        "uncontrolled_runtime": False,
    }
    write_json(root / BASE / "PROJECT_STOP_CONDITIONS.json", result)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.parse_args()
    result = build_project_stop_conditions(ROOT)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["stop_conditions_generated"] and result["uncontrolled_runtime"] is False else 1


if __name__ == "__main__":
    raise SystemExit(main())

