from __future__ import annotations

import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "runtime" / "action_registry" / "local_action_schema.json"
DOC_PATH = ROOT / "docs" / "local_action_schema.md"


class LocalActionSchemaTests(unittest.TestCase):
    def load_schema(self) -> dict:
        return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))

    def test_schema_and_document_exist(self) -> None:
        self.assertTrue(SCHEMA_PATH.exists())
        self.assertTrue(DOC_PATH.exists())

    def test_action_type_whitelist_is_explicit(self) -> None:
        schema = self.load_schema()

        self.assertEqual(schema["execution_mode"], "local_action")
        self.assertEqual(
            set(schema["allowed_action_types"]),
            {"write_file", "append_file", "copy_file", "update_json_value"},
        )

    def test_required_fields_are_declared_for_each_action_type(self) -> None:
        schema = self.load_schema()
        actions = schema["actions"]

        self.assertEqual(
            set(actions["write_file"]["required_fields"]),
            {"action_id", "action_type", "target_path", "content"},
        )
        self.assertEqual(
            set(actions["append_file"]["required_fields"]),
            {"action_id", "action_type", "target_path", "content"},
        )
        self.assertEqual(
            set(actions["copy_file"]["required_fields"]),
            {"action_id", "action_type", "source_path", "target_path"},
        )
        self.assertEqual(
            set(actions["update_json_value"]["required_fields"]),
            {"action_id", "action_type", "target_path", "json_path", "value"},
        )

    def test_dangerous_action_types_are_not_allowed(self) -> None:
        schema = self.load_schema()
        allowed = set(schema["allowed_action_types"])
        forbidden = set(schema["forbidden_action_types"])

        self.assertFalse({"shell_command", "arbitrary_python", "delete_file"} & allowed)
        self.assertTrue({"shell_command", "arbitrary_python", "delete_file"} <= forbidden)

    def test_example_matches_schema_contract(self) -> None:
        schema = self.load_schema()
        example = schema["example"]

        self.assertEqual(example["execution_mode"], "local_action")
        self.assertTrue(set(schema["package_required_fields"]) <= set(example))
        self.assertIsInstance(example["actions"], list)
        self.assertGreaterEqual(len(example["actions"]), 1)

        action = example["actions"][0]
        action_type = action["action_type"]
        self.assertIn(action_type, schema["allowed_action_types"])
        self.assertTrue(set(schema["actions"][action_type]["required_fields"]) <= set(action))


if __name__ == "__main__":
    unittest.main()
