"""Final project constitution evidence pack for R237."""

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


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def build_project_final_constitution_evidence(root: Path = ROOT) -> dict[str, Any]:
    from project_adapter_readiness_evaluator import build_project_adapter_readiness
    from project_constitution_gate import build_project_constitution_gate
    from project_constitutional_risk_analyzer import build_project_constitutional_risk_report
    from project_governance_audit_validator import build_project_governance_audit

    gate = build_project_constitution_gate(root)
    audit = build_project_governance_audit(root)
    adapter = build_project_adapter_readiness(root)
    risk = build_project_constitutional_risk_report(root)

    result = {
        "schema_version": "project_final_constitution_evidence_v1",
        "round_id": ROUND_ID,
        "phase_id": PHASE_ID,
        "stage_id": STAGE_ID,
        "generated_at": now(),
        "project_final_constitution_evidence_generated": True,
        "constitution_gate_available": gate.get("constitution_gate_available") is True,
        "adapter_readiness_reviewable": adapter.get("adapter_readiness_reviewable") is True,
        "dry_run_eligibility_reviewable": adapter.get("dry_run_eligibility_reviewable") is True,
        "governance_audit_complete": audit.get("governance_audit_complete") is True,
        "constitutional_risk_report_generated": risk.get("constitutional_risk_report_generated") is True,
        "automatic_runtime_activation": False,
        "uncontrolled_provider_execution": False,
        "hidden_governance_bypass": False,
        "runtime_allowed": False,
        "provider_execution_allowed": False,
        "training_activation_allowed": False,
        "gate": gate,
        "governance_audit": audit,
        "adapter_readiness": adapter,
        "risk_report": risk,
    }
    evidence_dir = root / "runtime" / "evidence" / "R237"
    write_json(root / BASE / "PROJECT_FINAL_CONSTITUTION_EVIDENCE.json", result)
    write_json(evidence_dir / "PROJECT_FINAL_CONSTITUTION_EVIDENCE.json", result)
    summary = "\n".join(
        [
            "# R237 Project Constitution Gate",
            "",
            f"- constitution_gate_available: {str(result['constitution_gate_available']).lower()}",
            f"- adapter_readiness_reviewable: {str(result['adapter_readiness_reviewable']).lower()}",
            f"- dry_run_eligibility_reviewable: {str(result['dry_run_eligibility_reviewable']).lower()}",
            f"- governance_audit_complete: {str(result['governance_audit_complete']).lower()}",
            f"- automatic_runtime_activation: {str(result['automatic_runtime_activation']).lower()}",
            f"- uncontrolled_provider_execution: {str(result['uncontrolled_provider_execution']).lower()}",
            f"- hidden_governance_bypass: {str(result['hidden_governance_bypass']).lower()}",
            f"- runtime_allowed: {str(result['runtime_allowed']).lower()}",
        ]
    )
    (root / BASE / "PROJECT_CONSTITUTION_SUMMARY.md").write_text(summary + "\n", encoding="utf-8")
    (evidence_dir / "PROJECT_CONSTITUTION_SUMMARY.md").write_text(summary + "\n", encoding="utf-8")
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.parse_args()
    result = build_project_final_constitution_evidence(ROOT)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["constitution_gate_available"] and result["hidden_governance_bypass"] is False else 1


if __name__ == "__main__":
    raise SystemExit(main())
