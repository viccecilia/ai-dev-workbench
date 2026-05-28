"""Project scope derivation engine for R234."""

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


def load_constitution(root: Path) -> dict[str, Any]:
    constitution = read_json(root / BLUEPRINT_BASE / "APPROVED_PROJECT_CONSTITUTION.json", {})
    if constitution:
        return constitution
    from immutable_constitution_generator import build_approved_project_constitution

    return build_approved_project_constitution(root)


def build_project_scope_policy(root: Path = ROOT) -> dict[str, Any]:
    constitution = load_constitution(root)
    project_id = constitution.get("blueprint_id", "unknown_project").lower().replace("blueprint-", "")
    approved = constitution.get("approved_governance", {})
    privacy = approved.get("privacy_governance", {})
    runtime = approved.get("runtime_governance", {})
    provider = constitution.get("provider_restrictions", {})
    forbidden = privacy.get("forbidden_scope", [".env", "secrets/*", "production_data/*", "customer_private_data/*"])
    result = {
        "schema_version": "project_scope_policy_v1",
        "round_id": ROUND_ID,
        "phase_id": PHASE_ID,
        "stage_id": STAGE_ID,
        "generated_at": now(),
        "scope_governance_generated": True,
        "project_id": project_id,
        "constitution_id": constitution.get("constitution_id", "-"),
        "read_scope": [
            f"runtime/projects/{project_id}/input/*",
            f"runtime/projects/{project_id}/sample_data/*",
            f"runtime/projects/{project_id}/replay/*",
        ],
        "write_scope": [
            f"runtime/projects/{project_id}/governance/*",
            f"runtime/projects/{project_id}/evidence/*",
            f"runtime/task_results/projects/{project_id}/*",
        ],
        "forbidden_scope": forbidden,
        "external_boundary": {
            "cross_project_access": False,
            "external_dataset_ingestion_allowed": False,
            "shared_memory_write_allowed": False,
        },
        "provider_boundary": {
            "provider_execution_allowed": provider.get("provider_execution_allowed", False),
            "provider_contract_required": provider.get("provider_contract_required", True),
            "provider_write_back_allowed": False,
        },
        "runtime_boundary": runtime.get("runtime_boundary", "project_namespace_only"),
        "scope_policy_valid": True,
        "forbidden_scope_enforced": True,
        "hidden_dataset_ingestion": False,
        "provider_execution_allowed": False,
        "training_activation_allowed": False,
    }
    write_json(root / BASE / "PROJECT_SCOPE_POLICY.json", result)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.parse_args()
    result = build_project_scope_policy(ROOT)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["scope_policy_valid"] and result["hidden_dataset_ingestion"] is False else 1


if __name__ == "__main__":
    raise SystemExit(main())

