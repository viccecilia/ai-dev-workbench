from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
NEXT_GOAL_PATH = ROOT / "runtime" / "goal_state" / "NEXT_GOAL.md"
CONTRACT_PATH = ROOT / "docs" / "goal_to_round_contract.md"
REQUIRED_FIELDS = [
    "Goal ID:",
    "Goal Name:",
    "Goal Type:",
    "Target Scope:",
    "Allowed Actions:",
    "Forbidden Scope:",
    "Expected Output:",
    "Acceptance Criteria:",
]
DANGEROUS_ACTIONS = {
    "shell_command",
    "arbitrary_python",
    "delete_file",
    "network_request",
    "database_write",
}


class GoalToRoundContractTests(unittest.TestCase):
    def test_next_goal_example_exists(self) -> None:
        self.assertTrue(NEXT_GOAL_PATH.exists())

    def test_contract_document_exists(self) -> None:
        self.assertTrue(CONTRACT_PATH.exists())

    def test_required_fields_are_present_in_example_and_contract(self) -> None:
        goal_text = NEXT_GOAL_PATH.read_text(encoding="utf-8")
        contract_text = CONTRACT_PATH.read_text(encoding="utf-8")

        for field in REQUIRED_FIELDS:
            self.assertIn(field, goal_text)
            self.assertIn(f"`{field[:-1]}`", contract_text)

    def test_goal_type_supports_local_action(self) -> None:
        goal_text = NEXT_GOAL_PATH.read_text(encoding="utf-8")
        contract_text = CONTRACT_PATH.read_text(encoding="utf-8")

        self.assertIn("Goal Type: local_action", goal_text)
        self.assertIn("`local_action`", contract_text)

    def test_allowed_actions_do_not_include_dangerous_actions(self) -> None:
        goal_text = NEXT_GOAL_PATH.read_text(encoding="utf-8")
        allowed_section = goal_text.split("Allowed Actions:", 1)[1].split("Forbidden Scope:", 1)[0]

        for action in DANGEROUS_ACTIONS:
            self.assertNotIn(action, allowed_section)

    def test_contract_explicitly_forbids_dangerous_actions(self) -> None:
        contract_text = CONTRACT_PATH.read_text(encoding="utf-8")

        for action in DANGEROUS_ACTIONS:
            self.assertIn(f"`{action}`", contract_text)


if __name__ == "__main__":
    unittest.main()
