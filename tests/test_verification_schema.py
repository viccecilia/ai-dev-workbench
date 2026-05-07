from __future__ import annotations

import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VERIFICATION_SCHEMA_PATH = ROOT / "runtime" / "verification" / "verification_schema.json"
ACTION_SCHEMA_PATH = ROOT / "runtime" / "action_registry" / "local_action_schema.json"
CONTRACT_PATH = ROOT / "docs" / "verification_contract.md"


class VerificationSchemaTests(unittest.TestCase):
    def load_verification_schema(self) -> dict:
        return json.loads(VERIFICATION_SCHEMA_PATH.read_text(encoding="utf-8"))

    def load_action_schema(self) -> dict:
        return json.loads(ACTION_SCHEMA_PATH.read_text(encoding="utf-8"))

    def test_schema_and_contract_exist(self) -> None:
        self.assertTrue(VERIFICATION_SCHEMA_PATH.exists())
        self.assertTrue(CONTRACT_PATH.exists())

    def test_each_action_type_has_verification_strategy(self) -> None:
        schema = self.load_verification_schema()
        strategies = schema["strategies"]

        for action_type in ["write_file", "append_file", "copy_file", "update_json_value"]:
            self.assertIn(action_type, strategies)
            self.assertTrue(strategies[action_type]["strategy"])
            self.assertTrue(strategies[action_type]["checks"])

    def test_all_allowed_actions_have_verification_strategy(self) -> None:
        action_schema = self.load_action_schema()
        verification_schema = self.load_verification_schema()

        self.assertEqual(
            set(action_schema["allowed_action_types"]),
            set(verification_schema["strategies"]),
        )

    def test_unsupported_action_type_behavior_is_failure(self) -> None:
        schema = self.load_verification_schema()
        behavior = schema["unsupported_action_behavior"]

        self.assertEqual(behavior["status"], "failed")
        self.assertIn("unsupported action_type", behavior["reason"])

    def test_verification_is_required_and_not_empty(self) -> None:
        schema = self.load_verification_schema()

        self.assertTrue(schema["required"])
        self.assertTrue(schema["strategies"])
        for strategy in schema["strategies"].values():
            self.assertTrue(strategy["required_action_fields"])
            self.assertTrue(strategy["checks"])

    def test_contract_documents_each_strategy(self) -> None:
        contract = CONTRACT_PATH.read_text(encoding="utf-8")

        for action_type in ["write_file", "append_file", "copy_file", "update_json_value"]:
            self.assertIn(f"`{action_type}`", contract)


if __name__ == "__main__":
    unittest.main()
