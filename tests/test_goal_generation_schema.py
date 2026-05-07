from __future__ import annotations

import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "runtime" / "goal_state" / "goal_generation_schema.json"
CONTRACT_PATH = ROOT / "docs" / "goal_generation_contract.md"
REQUIRED_FIELDS = {
    "Goal ID",
    "Goal Name",
    "Goal Type",
    "Target Scope",
    "Allowed Actions",
    "Forbidden Scope",
    "Expected Output",
    "Acceptance Criteria",
}
DANGEROUS_ACTIONS = {
    "shell_command",
    "arbitrary_python",
    "delete_file",
    "network_request",
    "database_write",
}


class GoalGenerationSchemaTests(unittest.TestCase):
    def load_schema(self) -> dict:
        return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))

    def test_goal_schema_and_contract_exist(self) -> None:
        self.assertTrue(SCHEMA_PATH.exists())
        self.assertTrue(CONTRACT_PATH.exists())

    def test_required_output_fields_are_complete(self) -> None:
        schema = self.load_schema()

        self.assertEqual(set(schema["output_required_fields"]), REQUIRED_FIELDS)

    def test_generated_goals_are_limited_to_local_action(self) -> None:
        schema = self.load_schema()

        self.assertEqual(schema["supported_goal_types"], ["local_action"])
        self.assertEqual(schema["example_goal"]["Goal Type"], "local_action")

    def test_dangerous_actions_are_not_allowed(self) -> None:
        schema = self.load_schema()
        allowed = set(schema["allowed_actions"])
        forbidden = set(schema["forbidden_actions"])

        self.assertFalse(DANGEROUS_ACTIONS & allowed)
        self.assertTrue(DANGEROUS_ACTIONS <= forbidden)

    def test_example_goal_conforms_to_safety_limits(self) -> None:
        schema = self.load_schema()
        example = schema["example_goal"]

        self.assertTrue(REQUIRED_FIELDS <= set(example))
        self.assertEqual(example["Goal Type"], "local_action")
        self.assertTrue(set(example["Allowed Actions"]) <= set(schema["allowed_actions"]))
        self.assertTrue(example["Expected Output"][0].startswith("runtime/test_creation/"))

    def test_contract_documents_safety_restrictions(self) -> None:
        contract = CONTRACT_PATH.read_text(encoding="utf-8")

        self.assertIn("`Goal Type: local_action`", contract)
        for action in DANGEROUS_ACTIONS:
            self.assertIn(f"`{action}`", contract)


if __name__ == "__main__":
    unittest.main()
