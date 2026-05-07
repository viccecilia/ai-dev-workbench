from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.performance_analyzer import analyze_performance


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def write_result(root: Path, round_id: str, files_changed: list[str], declared_completion: bool = True) -> None:
    write_json(
        root / "results" / round_id / "RESULT.json",
        {
            "round_id": round_id,
            "task_id": f"TASK-{round_id}",
            "status": "collected",
            "declared_completion": declared_completion,
            "files_changed": files_changed,
            "tests_run": [],
            "known_risks": [],
        },
    )


def write_action_package(root: Path, round_id: str, action_type: str, target_path: str) -> None:
    write_json(
        root / "queue" / round_id / "ACTION_PACKAGE.json",
        {
            "round_id": round_id,
            "task_id": f"TASK-{round_id}",
            "execution_mode": "local_action",
            "actions": [
                {
                    "action_id": f"ACTION-{round_id}",
                    "action_type": action_type,
                    "target_path": target_path,
                    "content": "value",
                }
            ],
        },
    )


class PerformanceAnalyzerTests(unittest.TestCase):
    def test_detects_repeated_rounds(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_json(
                root / "queue.json",
                {
                    "rounds": [
                        {"round_id": "ROUND-AUTO-001", "path": str(root / "queue" / "ROUND-AUTO-001")},
                        {"round_id": "ROUND-AUTO-002", "path": str(root / "queue" / "ROUND-AUTO-002")},
                    ]
                },
            )
            for round_id in ["ROUND-AUTO-001", "ROUND-AUTO-002"]:
                write_result(root, round_id, ["runtime/test_creation/repeated.txt"])
                write_action_package(root, round_id, "append_file", "runtime/test_creation/repeated.txt")

            report = analyze_performance(
                results_root=root / "results",
                progress_path=root / "PROJECT_PROGRESS.json",
                queue_path=root / "queue.json",
                output_path=root / "PERFORMANCE_REPORT.json",
            )

            self.assertTrue(report["summary"]["repeated_rounds_detected"])
            self.assertEqual(report["repeated_rounds"][0]["round_ids"], ["ROUND-AUTO-001", "ROUND-AUTO-002"])

    def test_detects_low_value_round_without_file_changes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_json(root / "queue.json", {"rounds": [{"round_id": "ROUND-AUTO-001"}]})
            write_result(root, "ROUND-AUTO-001", [])

            report = analyze_performance(
                results_root=root / "results",
                progress_path=root / "PROJECT_PROGRESS.json",
                queue_path=root / "queue.json",
                output_path=root / "PERFORMANCE_REPORT.json",
            )

            self.assertTrue(report["summary"]["low_value_rounds_detected"])
            self.assertIn("no files_changed recorded", report["low_value_rounds"][0]["reasons"])

    def test_outputs_performance_report_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            output_path = root / "PERFORMANCE_REPORT.json"
            write_json(root / "queue.json", {"rounds": [{"round_id": "ROUND-AUTO-001"}]})
            write_json(root / "PROJECT_PROGRESS.json", {"total_rounds": 1, "accepted_rounds": 1})
            write_result(root, "ROUND-AUTO-001", ["runtime/test_creation/a.txt"])

            report = analyze_performance(
                results_root=root / "results",
                progress_path=root / "PROJECT_PROGRESS.json",
                queue_path=root / "queue.json",
                output_path=output_path,
            )
            saved = json.loads(output_path.read_text(encoding="utf-8"))

            self.assertTrue(output_path.exists())
            self.assertEqual(saved["status"], "performance_report_generated")
            self.assertEqual(report["metrics"]["analyzed_result_rounds"], 1)
            self.assertEqual(report["metrics"]["unique_files_changed"], 1)


if __name__ == "__main__":
    unittest.main()
