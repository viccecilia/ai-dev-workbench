"""Constitutional risk analyzer for R237."""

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


def build_project_constitutional_risk_report(root: Path = ROOT) -> dict[str, Any]:
    constitution = read_json(root / "runtime" / "project_blueprint" / "APPROVED_PROJECT_CONSTITUTION.json")
    scope = read_json(root / "runtime" / "project_scope_privacy" / "PROJECT_SCOPE_PRIVACY_EVIDENCE.json")
    training = read_json(root / "runtime" / "project_training_governance" / "PROJECT_TRAINING_GOVERNANCE_EVIDENCE.json")
    runtime = read_json(root / "runtime" / "project_runtime_governance" / "PROJECT_RUNTIME_GOVERNANCE_EVIDENCE.json")
    gate = read_json(root / BASE / "PROJECT_CONSTITUTION_GATE.json")

    risks = [
        {
            "risk_id": "restricted_privacy_default",
            "level": "high",
            "active": scope.get("privacy_classification", {}).get("privacy_classification") == "restricted",
            "mitigation": "privacy review and approved dataset boundary required before runtime data use",
        },
        {
            "risk_id": "provider_execution_blocked",
            "level": "critical",
            "active": training.get("provider_execution_allowed") is False,
            "mitigation": "provider execution remains manual-approved only",
        },
        {
            "risk_id": "runtime_entry_blocked",
            "level": "critical",
            "active": runtime.get("runtime_allowed") is False,
            "mitigation": "runtime entry requires a later controlled session gate",
        },
    ]
    unresolved = [risk["risk_id"] for risk in risks if risk["active"] and risk["risk_id"] == "runtime_entry_blocked"]
    result = {
        "schema_version": "project_constitutional_risk_report_v1",
        "round_id": ROUND_ID,
        "phase_id": PHASE_ID,
        "stage_id": STAGE_ID,
        "generated_at": now(),
        "constitutional_risk_report_generated": True,
        "default_risk_level": constitution.get("approved_governance", {}).get("risk_policy", {}).get("default_risk_level", "high"),
        "risk_review_required": True,
        "adapter_risk_reviewable": gate.get("constitution_gate_available") is True,
        "dry_run_risk_reviewable": gate.get("constitution_gate_available") is True,
        "risks": risks,
        "unresolved_blocking_risks": unresolved,
        "automatic_runtime_activation": False,
        "uncontrolled_provider_execution": False,
        "hidden_governance_bypass": False,
        "provider_execution_allowed": False,
        "training_activation_allowed": False,
    }
    write_json(root / BASE / "PROJECT_CONSTITUTIONAL_RISK_REPORT.json", result)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.parse_args()
    result = build_project_constitutional_risk_report(ROOT)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["constitutional_risk_report_generated"] and result["uncontrolled_provider_execution"] is False else 1


if __name__ == "__main__":
    raise SystemExit(main())
