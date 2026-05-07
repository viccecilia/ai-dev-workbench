from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.decision_engine import decide_from_verification
from scripts.round_strategy_engine import generate_round_strategy


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def failed_verification(reason: str, action_checks: list[dict] | None = None) -> dict:
    return {
        "round_id": "ROUND-FAIL",
        "status": "failed",
        "passed": False,
        "checks": {"actions_passed": False},
        "reasons": [reason] if reason else [],
        "action_checks": action_checks or [],
    }


class DecisionEngineTests(unittest.TestCase):
    def decide(self, verification: dict) -> dict:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            verification_path = root / "VERIFICATION_RESULT.json"
            output_path = root / "DECISION_RESULT.json"
            write_json(verification_path, verification)
            result = decide_from_verification(verification_path=verification_path, output_path=output_path)

            self.assertTrue(output_path.exists())
            return result

    def test_missing_file_classifies_as_missing_output(self) -> None:
        result = self.decide(failed_verification("ACTION-001: target file is missing."))

        self.assertEqual(result["decision"], "retry_with_fix")
        self.assertEqual(result["failure_type"], "missing_output")

    def test_wrong_content_classifies_as_content_mismatch(self) -> None:
        result = self.decide(failed_verification("ACTION-001: target content does not match expected ordered text content."))

        self.assertEqual(result["decision"], "retry_with_fix")
        self.assertEqual(result["failure_type"], "content_mismatch")
        self.assertEqual(result["reason"], "target content does not match expected")

    def test_partial_execution_classifies_as_partial_execution(self) -> None:
        result = self.decide(
            failed_verification(
                "",
                action_checks=[
                    {"action_id": "ACTION-001", "passed": True, "reasons": []},
                    {"action_id": "ACTION-002", "passed": False, "reasons": ["ACTION-002: target file is missing."]},
                ],
            )
        )

        self.assertEqual(result["failure_type"], "partial_execution")

    def test_json_error_classifies_as_json_mismatch(self) -> None:
        result = self.decide(failed_verification("ACTION-001: JSON key path value does not equal action.value."))

        self.assertEqual(result["failure_type"], "json_mismatch")

    def test_passed_verification_continues(self) -> None:
        result = self.decide({"round_id": "ROUND-OK", "status": "passed", "passed": True})

        self.assertEqual(result["decision"], "continue")
        self.assertEqual(result["failure_type"], "")

    def test_retry_with_fix_decision_drives_refinement_strategy(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            phase_path = root / "CURRENT_PHASE.json"
            decision_path = root / "DECISION_RESULT.json"
            output_path = root / "ROUND_STRATEGY.json"
            write_json(phase_path, {"phase": "execution", "confidence": "high"})
            write_json(decision_path, {"decision": "retry_with_fix", "failure_type": "content_mismatch"})

            strategy = generate_round_strategy(
                phase_path=phase_path,
                decision_path=decision_path,
                results_root=root / "results",
                output_path=output_path,
            )

            self.assertEqual(strategy["strategy"], "refinement")
            self.assertEqual(strategy["next_round_type"], "FIX_ROUND")


if __name__ == "__main__":
    unittest.main()
