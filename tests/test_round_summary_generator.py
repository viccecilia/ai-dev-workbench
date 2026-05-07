from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.round_summary_generator import generate_round_summary


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


class RoundSummaryGeneratorTests(unittest.TestCase):
    def test_generates_round_summary_with_required_sections(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = root / "results" / "ROUND-SUMMARY"
            write_json(
                archive / "RESULT.json",
                {
                    "round_id": "ROUND-SUMMARY",
                    "task_id": "TASK-SUMMARY",
                    "status": "collected",
                    "declared_completion": True,
                    "files_changed": ["runtime/test_creation/summary.txt"],
                    "known_risks": [],
                },
            )
            (archive / "TASK_RESULTS").mkdir(parents=True)
            (archive / "TASK_RESULTS" / "TASK-SUMMARY.md").write_text(
                "# Task Result\n\nTask: `TASK-SUMMARY`\n\nStatus: `collected`\n",
                encoding="utf-8",
            )
            write_json(
                root / "verification" / "VERIFICATION_RESULT.json",
                {
                    "round_id": "ROUND-SUMMARY",
                    "status": "passed",
                    "passed": True,
                    "checks": {"result_exists": True},
                },
            )
            write_json(
                root / "verification" / "GATE_DECISION.json",
                {
                    "round_id": "ROUND-SUMMARY",
                    "gate_status": "pass",
                    "next_allowed_action": "start_next_ready_round",
                    "checks": {"verification_passed": True},
                    "reasons": [],
                },
            )

            result = generate_round_summary(
                round_id="ROUND-SUMMARY",
                results_root=root / "results",
                verification_dir=root / "verification",
            )
            summary_path = archive / "ROUND_SUMMARY.md"
            content = summary_path.read_text(encoding="utf-8")

            self.assertEqual(result["status"], "summary_generated")
            self.assertTrue(summary_path.exists())
            self.assertIn("## What Changed", content)
            self.assertIn("## Task Status", content)
            self.assertIn("## Verification Result", content)
            self.assertIn("## Test Output", content)
            self.assertIn("## Collaboration Acceptance", content)
            self.assertIn("## Incomplete Or Risks", content)
            self.assertIn("## Next Recommendation", content)
            self.assertIn("runtime/test_creation/summary.txt", content)
            self.assertIn("TASK-SUMMARY", content)
            self.assertIn("Workbench Gate passed this round.", content)

    def test_missing_optional_evidence_still_generates_summary(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = root / "results" / "ROUND-MISSING-EVIDENCE"
            archive.mkdir(parents=True)

            result = generate_round_summary(
                round_id="ROUND-MISSING-EVIDENCE",
                results_root=root / "results",
                verification_dir=root / "verification",
            )
            content = (archive / "ROUND_SUMMARY.md").read_text(encoding="utf-8")

            self.assertEqual(result["status"], "summary_generated")
            self.assertFalse(result["result_exists"])
            self.assertIn("No changed files recorded in RESULT.json.", content)
            self.assertIn("No matching gate decision was found for this round.", content)

    def test_summary_can_be_generated_from_result_test_output_and_task_results(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = root / "results" / "ROUND-AUTO-SUMMARY"
            write_json(
                archive / "RESULT.json",
                {
                    "round_id": "ROUND-AUTO-SUMMARY",
                    "task_id": "TASK-AUTO-SUMMARY",
                    "status": "collected",
                    "declared_completion": True,
                    "files_changed": ["runtime/test_creation/auto_summary.txt"],
                    "known_risks": ["manual inspection recommended"],
                },
            )
            (archive / "TEST_OUTPUT.md").parent.mkdir(parents=True, exist_ok=True)
            (archive / "TEST_OUTPUT.md").write_text("# Test Output\n\n- tests passed\n", encoding="utf-8")
            (archive / "TASK_RESULTS").mkdir(parents=True, exist_ok=True)
            (archive / "TASK_RESULTS" / "TASK-AUTO-SUMMARY.md").write_text(
                "# Task Result\n\nTask: `TASK-AUTO-SUMMARY`\n\nStatus: `collected`\n",
                encoding="utf-8",
            )

            generate_round_summary(
                round_id="ROUND-AUTO-SUMMARY",
                results_root=root / "results",
                verification_dir=root / "verification",
            )
            content = (archive / "ROUND_SUMMARY.md").read_text(encoding="utf-8")

            self.assertIn("runtime/test_creation/auto_summary.txt", content)
            self.assertIn("TASK-AUTO-SUMMARY", content)
            self.assertIn("manual inspection recommended", content)
            self.assertIn("tests passed", content)


if __name__ == "__main__":
    unittest.main()
