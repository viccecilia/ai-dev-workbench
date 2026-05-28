"""Project adapter readiness evaluator for R237."""

from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
ROUND_ID = "R237_PROJECT_CONSTITUTION_GATE"
PHASE_ID = "PHASE-5"
STAGE_ID = "STAGE-5K"
BASE = Path("runtime") / "project_constitution_gate"


def now() -> str:
    return datetime.now().replace(microsecond=0).isoformat()


def read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def build_project_adapter_readiness(root: Path = ROOT) -> dict[str, Any]:
    gate = read_json(root / BASE / "PROJECT_CONSTITUTION_GATE.json")
    scope = read_json(root / "runtime" / "project_scope_privacy" / "PROJECT_SCOPE_PRIVACY_EVIDENCE.json")
    training = read_json(root / "runtime" / "project_training_governance" / "PROJECT_TRAINING_GOVERNANCE_EVIDENCE.json")
    runtime = read_json(root / "runtime" / "project_runtime_governance" / "PROJECT_RUNTIME_GOVERNANCE_EVIDENCE.json")

    adapter_ready = (
        gate.get("constitution_gate_available") is True
        and scope.get("project_scope_gate_passed") is True
        and training.get("contract_valid") is True
        and runtime.get("runtime_legality_valid") is True
    )
    result = {
        "schema_version": "project_adapter_readiness_v1",
        "round_id": ROUND_ID,
        "phase_id": PHASE_ID,
        "stage_id": STAGE_ID,
        "generated_at": now(),
        "adapter_readiness_reviewable": adapter_ready,
        "adapter_readiness": "reviewable" if adapter_ready else "blocked",
        "dry_run_eligibility_reviewable": adapter_ready,
        "dry_run_eligibility": "mock_or_local_dry_run_only" if adapter_ready else "blocked",
        "controlled_runtime_preparation_reviewable": adapter_ready,
        "provider_restriction_compatibility": training.get("provider_execution_allowed") is False and runtime.get("provider_execution_allowed") is False,
        "scope_compatibility": scope.get("forbidden_scope_enforced") is True and scope.get("hidden_dataset_ingestion") is False,
        "runtime_compatibility": runtime.get("runtime_allowed") is False and runtime.get("uncontrolled_runtime") is False,
        "automatic_runtime_activation": False,
        "uncontrolled_provider_execution": False,
        "hidden_governance_bypass": False,
        "provider_execution_allowed": False,
        "training_activation_allowed": False,
    }
    write_json(root / BASE / "PROJECT_ADAPTER_READINESS.json", result)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.parse_args()
    result = build_project_adapter_readiness(ROOT)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["adapter_readiness_reviewable"] and result["automatic_runtime_activation"] is False else 1


if __name__ == "__main__":
    raise SystemExit(main())
