from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.summary_consistency_checker import check_summary_consistency


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def seed_round(root: Path, round_id: str = "ROUND-CHECK") -> Path:
    archive = root / "results" / round_id
    write_json(
        archive / "RESULT.json",
        {
            "round_id": round_id,
            "status": "collected",
            "declared_completion": True,
            "files_changed": ["runtime/test_creation/codex_test_marker.txt"],
        },
    )
    write_text(archive / "PATCH_SUMMARY.md", "# Patch Summary\n\nChanged runtime/test_creation/codex_test_marker.txt")
    write_text(
        archive / "ROUND_SUMMARY.md",
        """# Round Summary

## What Changed

- runtime/test_creation/codex_test_marker.txt

## Task Status

- completed successfully
""",
    )
    return archive


class SummaryConsistencyCheckerTests(unittest.TestCase):
    def test_consistent_summary_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            seed_round(root)

            result = check_summary_consistency("ROUND-CHECK", results_root=root / "results")

            self.assertTrue(result["passed"])
            self.assertTrue(result["checks"]["result_files_mentioned"])
            self.assertTrue(result["checks"]["patch_changes_mentioned_in_round_summary"])
            self.assertTrue(result["checks"]["status_consistent"])

    def test_result_change_with_no_summary_mention_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = seed_round(root)
            write_text(archive / "PATCH_SUMMARY.md", "# Patch Summary\n\nChanged another thing.")
            write_text(archive / "ROUND_SUMMARY.md", "# Round Summary\n\nNo modifications were made.")

            result = check_summary_consistency("ROUND-CHECK", results_root=root / "results")

            self.assertFalse(result["passed"])
            self.assertFalse(result["checks"]["result_files_mentioned"])

    def test_patch_summary_file_missing_from_round_summary_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = seed_round(root)
            write_text(archive / "PATCH_SUMMARY.md", "# Patch Summary\n\nChanged runtime/test_creation/patch_only.txt")
            write_text(
                archive / "ROUND_SUMMARY.md",
                """# Round Summary

## What Changed

- runtime/test_creation/codex_test_marker.txt
""",
            )

            result = check_summary_consistency("ROUND-CHECK", results_root=root / "results")

            self.assertFalse(result["passed"])
            self.assertFalse(result["checks"]["patch_changes_mentioned_in_round_summary"])
            self.assertEqual(result["missing_patch_paths"], ["runtime/test_creation/patch_only.txt"])

    def test_status_conflict_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = seed_round(root)
            write_json(
                archive / "RESULT.json",
                {
                    "round_id": "ROUND-CHECK",
                    "status": "blocked",
                    "declared_completion": False,
                    "files_changed": ["runtime/test_creation/codex_test_marker.txt"],
                },
            )
            write_text(
                archive / "ROUND_SUMMARY.md",
                """# Round Summary

## What Changed

- runtime/test_creation/codex_test_marker.txt

## Task Status

- completed successfully
""",
            )

            result = check_summary_consistency("ROUND-CHECK", results_root=root / "results")

            self.assertFalse(result["passed"])
            self.assertFalse(result["checks"]["status_consistent"])


if __name__ == "__main__":
    unittest.main()
