from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.strategy_optimizer import optimize_strategy


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


class StrategyOptimizerTests(unittest.TestCase):
    def test_repeated_behavior_generates_redirect_execution_advice(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            report_path = root / "PERFORMANCE_REPORT.json"
            write_json(
                report_path,
                {
                    "summary": {
                        "repeated_rounds_detected": True,
                        "low_value_rounds_detected": False,
                    },
                    "metrics": {
                        "repeated_round_ratio": 0.5,
                        "low_value_round_ratio": 0,
                    },
                    "repeated_rounds": [{"round_ids": ["ROUND-1", "ROUND-2"]}],
                    "low_value_rounds": [],
                },
            )

            result = optimize_strategy(report_path, root / "STRATEGY_OPTIMIZATION.json")

            self.assertEqual(result["action"], "redirect_execution")
            self.assertEqual(result["new_strategy"], "expansion_safe")
            self.assertIn("polish exhausted", result["reason"])
            self.assertEqual(result["policy_adjustments"]["prefer_next_strategy"], "expansion_safe")
            self.assertEqual(result["policy_adjustments"]["new_strategy"], "expansion_safe")

    def test_low_value_behavior_generates_distinct_value_policy(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            report_path = root / "PERFORMANCE_REPORT.json"
            write_json(
                report_path,
                {
                    "summary": {
                        "repeated_rounds_detected": False,
                        "low_value_rounds_detected": True,
                    },
                    "metrics": {
                        "repeated_round_ratio": 0,
                        "low_value_round_ratio": 0.4,
                    },
                    "repeated_rounds": [],
                    "low_value_rounds": [{"round_id": "ROUND-1"}],
                },
            )

            result = optimize_strategy(report_path, root / "STRATEGY_OPTIMIZATION.json")

            self.assertEqual(result["action"], "require_distinct_value")
            self.assertTrue(result["policy_adjustments"]["require_distinct_target"])
            self.assertTrue(result["policy_adjustments"]["require_value_note"])

    def test_outputs_strategy_optimization_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            report_path = root / "PERFORMANCE_REPORT.json"
            output_path = root / "STRATEGY_OPTIMIZATION.json"
            write_json(
                report_path,
                {
                    "summary": {
                        "repeated_rounds_detected": False,
                        "low_value_rounds_detected": False,
                    },
                    "metrics": {},
                    "repeated_rounds": [],
                    "low_value_rounds": [],
                },
            )

            result = optimize_strategy(report_path, output_path)
            saved = json.loads(output_path.read_text(encoding="utf-8"))

            self.assertTrue(output_path.exists())
            self.assertEqual(saved["status"], "strategy_optimization_generated")
            self.assertEqual(result["action"], "continue_current_strategy")


if __name__ == "__main__":
    unittest.main()
