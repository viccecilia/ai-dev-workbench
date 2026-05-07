from __future__ import annotations

import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MAP_PATH = ROOT / "runtime" / "project_state" / "strategy_action_map.json"
EXPECTED_STRATEGIES = {"expansion", "refinement", "polish"}


class StrategyActionMapTests(unittest.TestCase):
    def load_map(self) -> dict:
        return json.loads(MAP_PATH.read_text(encoding="utf-8"))

    def test_strategy_action_map_exists(self) -> None:
        self.assertTrue(MAP_PATH.exists())

    def test_each_strategy_has_action_mapping(self) -> None:
        data = self.load_map()
        strategies = data["strategies"]

        self.assertEqual(set(strategies), EXPECTED_STRATEGIES)
        for name, item in strategies.items():
            with self.subTest(strategy=name):
                self.assertTrue(item["allowed_actions"])
                self.assertTrue(item["forbidden_actions"])
                self.assertIn("next_round_type", item)
                self.assertEqual(item["must_target_scope"], "runtime/test_creation/")

    def test_expansion_does_not_allow_append_file(self) -> None:
        expansion = self.load_map()["strategies"]["expansion"]

        self.assertEqual(expansion["allowed_actions"], ["write_file"])
        self.assertIn("append_file", expansion["forbidden_actions"])

    def test_polish_does_not_allow_new_path_write_file(self) -> None:
        polish = self.load_map()["strategies"]["polish"]

        self.assertIn("append_file", polish["allowed_actions"])
        self.assertIn("verify_only", polish["allowed_actions"])
        self.assertIn("write_file", polish["forbidden_actions"])
        self.assertEqual(polish["path_policy"], "existing_path_only")

    def test_refinement_can_modify_existing_resources(self) -> None:
        refinement = self.load_map()["strategies"]["refinement"]

        self.assertIn("append_file", refinement["allowed_actions"])
        self.assertIn("update_json_value", refinement["allowed_actions"])
        self.assertEqual(refinement["path_policy"], "existing_path_only")

    def test_no_strategy_allows_dangerous_action(self) -> None:
        dangerous = {"shell_command", "arbitrary_python", "delete_file", "network_request", "database_write"}
        strategies = self.load_map()["strategies"]

        for name, item in strategies.items():
            with self.subTest(strategy=name):
                self.assertFalse(dangerous & set(item["allowed_actions"]))
                self.assertTrue(dangerous <= set(item["forbidden_actions"]))


if __name__ == "__main__":
    unittest.main()
