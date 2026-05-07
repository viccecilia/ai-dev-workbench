from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.goal_parser import parse_goal_file, parse_goal_text


VALID_GOAL = """Goal ID: GOAL-AUTO-001
Goal Name: Create auto generated marker file
Goal Type: local_action
Target Scope: runtime/test_creation/
Allowed Actions:
- write_file
Forbidden Scope:
- scripts/
- ui/
- runtime/kernel/
- *.db
Expected Output:
- runtime/test_creation/round_auto_001_marker.txt
Acceptance Criteria:
- marker file exists
- marker file contains GOAL-AUTO-001
"""


class GoalParserTests(unittest.TestCase):
    def test_valid_next_goal_parses(self) -> None:
        result = parse_goal_text(VALID_GOAL)

        self.assertTrue(result["passed"], result["errors"])
        self.assertEqual(result["goal_id"], "GOAL-AUTO-001")
        self.assertEqual(result["goal_name"], "Create auto generated marker file")
        self.assertEqual(result["goal_type"], "local_action")
        self.assertEqual(result["target_scope"], "runtime/test_creation/")

    def test_missing_goal_id_fails(self) -> None:
        result = parse_goal_text(VALID_GOAL.replace("Goal ID: GOAL-AUTO-001\n", ""))

        self.assertFalse(result["passed"])
        self.assertIn("missing required field: Goal ID", result["errors"])

    def test_missing_expected_output_fails(self) -> None:
        text = VALID_GOAL.replace(
            "Expected Output:\n- runtime/test_creation/round_auto_001_marker.txt\n",
            "",
        )

        result = parse_goal_text(text)

        self.assertFalse(result["passed"])
        self.assertIn("missing required field: Expected Output", result["errors"])

    def test_forbidden_scope_parses_as_list(self) -> None:
        result = parse_goal_text(VALID_GOAL)

        self.assertEqual(result["forbidden_scope"], ["scripts/", "ui/", "runtime/kernel/", "*.db"])

    def test_allowed_actions_parses_as_list(self) -> None:
        result = parse_goal_text(VALID_GOAL)

        self.assertEqual(result["allowed_actions"], ["write_file"])

    def test_parse_goal_file_writes_output_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            goal_path = root / "NEXT_GOAL.md"
            output_path = root / "PARSED_GOAL.json"
            goal_path.write_text(VALID_GOAL, encoding="utf-8")

            result = parse_goal_file(goal_path=goal_path, output_path=output_path)
            saved = json.loads(output_path.read_text(encoding="utf-8"))

            self.assertTrue(result["passed"])
            self.assertTrue(output_path.exists())
            self.assertEqual(saved["goal_id"], "GOAL-AUTO-001")

    def test_optional_recovery_metadata_parses(self) -> None:
        result = parse_goal_text(
            VALID_GOAL.replace(
                "Goal Type: local_action\n",
                "Goal Type: local_action\nReason: decision_retry_with_fix\nFailure Type: missing_output\n",
            )
        )

        self.assertTrue(result["passed"], result["errors"])
        self.assertEqual(result["reason"], "decision_retry_with_fix")
        self.assertEqual(result["failure_type"], "missing_output")


if __name__ == "__main__":
    unittest.main()
