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


class ControlRoomPerformancePanelTests(unittest.TestCase):
    def test_performance_panel_reads_ratios_action_and_applied_state(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            project_state = root / "runtime" / "project_state"
            write_json(
                project_state / "PERFORMANCE_REPORT.json",
                {
                    "summary": {"efficiency_needs_attention": True},
                    "metrics": {
                        "repeated_round_ratio": 0.53,
                        "low_value_round_ratio": 0.42,
                        "repeated_rounds_count": 7,
                        "low_value_rounds_count": 5,
                        "analyzed_result_rounds": 13,
                    },
                    "recommendations": ["Reduce repeated polish loops"],
                },
            )
            write_json(
                project_state / "STRATEGY_OPTIMIZATION.json",
                {
                    "action": "redirect_execution",
                    "new_strategy": "expansion_safe",
                    "reason": "polish exhausted",
                },
            )
            write_json(project_state / "ROUND_STRATEGY.json", {"strategy": "expansion_safe"})

            with patch.object(control_room, "ROOT", root), patch.object(control_room, "RUNTIME", root / "runtime"), patch.object(control_room, "PROJECT_STATE", project_state):
                state = control_room.build_performance_panel_state()

            self.assertEqual(state["repeated_round_ratio"], 0.53)
            self.assertEqual(state["low_value_round_ratio"], 0.42)
            self.assertEqual(state["optimization_action"], "redirect_execution")
            self.assertTrue(state["optimization_applied"])
            self.assertEqual(state["current_strategy"], "expansion_safe")

    def test_performance_panel_falls_back_when_files_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch.object(control_room, "ROOT", root), patch.object(control_room, "RUNTIME", root / "runtime"), patch.object(control_room, "PROJECT_STATE", root / "runtime" / "project_state"):
                state = control_room.build_performance_panel_state()

            self.assertFalse(state["performance_exists"])
            self.assertEqual(state["repeated_round_ratio"], 0)
            self.assertEqual(state["optimization_action"], "none")
            self.assertFalse(state["optimization_applied"])


if __name__ == "__main__":
    unittest.main()
