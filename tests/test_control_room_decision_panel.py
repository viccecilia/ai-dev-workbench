from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import ui.workbench_control_room as control_room


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


class ControlRoomDecisionPanelTests(unittest.TestCase):
    def test_decision_panel_reads_strategy_reason_and_optimization_shift(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            project_state = root / "runtime" / "project_state"
            write_json(
                project_state / "ROUND_STRATEGY.json",
                {
                    "strategy": "expansion_safe",
                    "next_round_type": "EXPANSION_SAFE_ROUND",
                    "phase": "stabilization",
                    "reason": "strategy optimization redirects execution",
                    "strategy_optimization": {
                        "action": "redirect_execution",
                        "reason": "polish exhausted",
                    },
                },
            )
            write_json(
                project_state / "STRATEGY_OPTIMIZATION.json",
                {
                    "action": "redirect_execution",
                    "new_strategy": "expansion_safe",
                    "reason": "polish exhausted, require new distinct target",
                    "policy_adjustments": {"new_strategy": "expansion_safe"},
                },
            )

            with patch.object(control_room, "ROOT", root), patch.object(control_room, "RUNTIME", root / "runtime"), patch.object(control_room, "PROJECT_STATE", project_state), patch.object(control_room, "DECISION", root / "runtime" / "decision"):
                state = control_room.build_decision_panel_state()

            self.assertEqual(state["source"], "optimization")
            self.assertEqual(state["current_strategy"], "expansion_safe")
            self.assertEqual(state["reason"], "strategy optimization redirects execution")
            self.assertEqual(state["optimization_action"], "redirect_execution")
            self.assertTrue(state["strategy_shift"])
            self.assertEqual(state["previous_strategy"], "polish")

    def test_decision_panel_falls_back_when_files_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch.object(control_room, "ROOT", root), patch.object(control_room, "RUNTIME", root / "runtime"), patch.object(control_room, "PROJECT_STATE", root / "runtime" / "project_state"), patch.object(control_room, "DECISION", root / "runtime" / "decision"):
                state = control_room.build_decision_panel_state()

            self.assertEqual(state["source"], "phase")
            self.assertEqual(state["current_strategy"], "unknown")
            self.assertFalse(state["strategy_shift"])


if __name__ == "__main__":
    unittest.main()
