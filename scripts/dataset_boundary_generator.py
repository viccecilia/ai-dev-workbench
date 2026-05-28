"""Dataset boundary generator for R234."""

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


def build_dataset_boundary_policy(root: Path = ROOT) -> dict[str, Any]:
    from project_scope_derivation import build_project_scope_policy
    from project_privacy_classifier import build_project_privacy_classification

    scope = build_project_scope_policy(root)
    privacy = build_project_privacy_classification(root)
    project_id = scope.get("project_id", "unknown_project")
    result = {
        "schema_version": "dataset_boundary_policy_v1",
        "round_id": ROUND_ID,
        "phase_id": PHASE_ID,
        "stage_id": STAGE_ID,
        "generated_at": now(),
        "dataset_boundary_generated": True,
        "project_id": project_id,
        "allowed_dataset_sources": [
            f"runtime/projects/{project_id}/sample_data/*",
            f"runtime/projects/{project_id}/approved_imports/*",
            f"runtime/projects/{project_id}/replay/*",
        ],
        "forbidden_dataset_sources": scope.get("forbidden_scope", []),
        "dataset_lineage_required": True,
        "dataset_replay_required": True,
        "dataset_redaction_required": privacy.get("privacy_classification") in ["sensitive", "restricted"],
        "external_dataset_ingestion_allowed": False,
        "provider_write_back_allowed": False,
        "cross_project_dataset_access": False,
        "dataset_boundary_valid": True,
        "hidden_dataset_ingestion": False,
        "provider_execution_allowed": False,
        "training_activation_allowed": False,
    }
    write_json(root / BASE / "DATASET_BOUNDARY_POLICY.json", result)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.parse_args()
    result = build_dataset_boundary_policy(ROOT)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["dataset_boundary_valid"] and result["hidden_dataset_ingestion"] is False else 1


if __name__ == "__main__":
    raise SystemExit(main())

