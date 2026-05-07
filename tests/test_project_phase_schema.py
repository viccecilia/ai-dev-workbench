from __future__ import annotations

import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "runtime" / "project_state" / "project_phase_schema.json"
CONTRACT_PATH = ROOT / "docs" / "project_phase_contract.md"
EXPECTED_PHASES = [
    "blueprint",
    "structure",
    "execution",
    "refinement",
    "stabilization",
    "product",
]


class ProjectPhaseSchemaTests(unittest.TestCase):
    def load_schema(self) -> dict:
        return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))

    def test_phase_schema_and_contract_exist(self) -> None:
        self.assertTrue(SCHEMA_PATH.exists())
        self.assertTrue(CONTRACT_PATH.exists())

    def test_each_expected_phase_is_defined(self) -> None:
        schema = self.load_schema()

        self.assertEqual(schema["phase_order"], EXPECTED_PHASES)
        self.assertEqual(sorted(schema["phases"]), sorted(EXPECTED_PHASES))

    def test_each_phase_has_required_fields(self) -> None:
        schema = self.load_schema()

        for phase in EXPECTED_PHASES:
            with self.subTest(phase=phase):
                phase_data = schema["phases"][phase]
                self.assertIsInstance(phase_data.get("signals"), list)
                self.assertTrue(phase_data["signals"])
                self.assertIsInstance(phase_data.get("allowed_round_types"), list)
                self.assertTrue(phase_data["allowed_round_types"])
                self.assertIsInstance(phase_data.get("forbidden_actions"), list)
                self.assertTrue(phase_data["forbidden_actions"])

    def test_no_undefined_phase_exists(self) -> None:
        schema = self.load_schema()

        self.assertEqual(set(schema["phase_order"]), set(schema["phases"].keys()))

    def test_contract_mentions_all_phases(self) -> None:
        contract = CONTRACT_PATH.read_text(encoding="utf-8")

        for phase in EXPECTED_PHASES:
            self.assertIn(f"`{phase}`", contract)


if __name__ == "__main__":
    unittest.main()
