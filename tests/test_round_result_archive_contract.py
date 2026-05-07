from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CONTRACT_PATH = ROOT / "docs" / "round_result_archive_contract.md"


class RoundResultArchiveContractTests(unittest.TestCase):
    def test_contract_exists(self) -> None:
        self.assertTrue(CONTRACT_PATH.exists())

    def test_contract_defines_round_result_directory(self) -> None:
        content = CONTRACT_PATH.read_text(encoding="utf-8")

        self.assertIn("runtime/results/{ROUND_ID}/", content)

    def test_contract_lists_required_round_artifacts(self) -> None:
        content = CONTRACT_PATH.read_text(encoding="utf-8")

        for artifact in [
            "RESULT.json",
            "PATCH_SUMMARY.md",
            "TEST_OUTPUT.md",
            "CONCLUSION.md",
            "TASK_RESULTS/",
            "ROUND_SUMMARY.md",
        ]:
            self.assertIn(artifact, content)

    def test_contract_names_round_archive_as_single_source_of_truth(self) -> None:
        content = CONTRACT_PATH.read_text(encoding="utf-8")

        self.assertIn("single local source of truth", content)
        self.assertIn("Workbench Gate", content)


if __name__ == "__main__":
    unittest.main()
