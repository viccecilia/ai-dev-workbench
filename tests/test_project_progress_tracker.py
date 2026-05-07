from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.project_progress_tracker import track_project_progress


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


class ProjectProgressTrackerTests(unittest.TestCase):
    def test_counts_round_statuses(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            queue_path = root / "queue.json"
            write_json(
                queue_path,
                {
                    "rounds": [
                        {"id": "ROUND-A", "status": "accepted"},
                        {"id": "ROUND-B", "status": "failed"},
                        {"id": "ROUND-C", "status": "blocked"},
                        {"id": "ROUND-D", "status": "ready"},
                    ]
                },
            )

            result = track_project_progress(
                queue_path=queue_path,
                phase_path=root / "CURRENT_PHASE.json",
                strategy_path=root / "ROUND_STRATEGY.json",
                results_root=root / "results",
                output_path=root / "PROJECT_PROGRESS.json",
            )

            self.assertEqual(result["total_rounds"], 4)
            self.assertEqual(result["accepted_rounds"], 1)
            self.assertEqual(result["failed_rounds"], 1)
            self.assertEqual(result["blocked_rounds"], 1)
            self.assertEqual(result["ready_rounds"], 1)

    def test_reads_current_phase_and_strategy(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_json(root / "queue.json", {"rounds": []})
            write_json(root / "CURRENT_PHASE.json", {"phase": "stabilization", "confidence": "high"})
            write_json(root / "ROUND_STRATEGY.json", {"strategy": "polish", "next_round_type": "POLISH_ROUND"})

            result = track_project_progress(
                queue_path=root / "queue.json",
                phase_path=root / "CURRENT_PHASE.json",
                strategy_path=root / "ROUND_STRATEGY.json",
                results_root=root / "results",
                output_path=root / "PROJECT_PROGRESS.json",
            )

            self.assertEqual(result["current_phase"], "stabilization")
            self.assertEqual(result["current_phase_confidence"], "high")
            self.assertEqual(result["current_strategy"], "polish")
            self.assertEqual(result["current_strategy_round_type"], "POLISH_ROUND")

    def test_identifies_latest_round(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_json(
                root / "queue.json",
                {
                    "rounds": [
                        {"id": "ROUND-A", "status": "accepted"},
                        {
                            "id": "ROUND-B",
                            "round_id": "ROUND-B",
                            "status": "ready",
                            "path": "workbench_execution_queue/ROUND-B",
                            "task_id": "TASK-B",
                            "execution_mode": "local_action",
                        },
                    ]
                },
            )

            result = track_project_progress(
                queue_path=root / "queue.json",
                phase_path=root / "CURRENT_PHASE.json",
                strategy_path=root / "ROUND_STRATEGY.json",
                results_root=root / "results",
                output_path=root / "PROJECT_PROGRESS.json",
            )

            self.assertEqual(result["latest_round"]["round_id"], "ROUND-B")
            self.assertEqual(result["latest_round"]["status"], "ready")
            self.assertEqual(result["latest_round"]["task_id"], "TASK-B")

    def test_generates_project_progress_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            output_path = root / "PROJECT_PROGRESS.json"
            write_json(root / "queue.json", {"rounds": [{"id": "ROUND-A", "status": "accepted"}]})

            result = track_project_progress(
                queue_path=root / "queue.json",
                phase_path=root / "CURRENT_PHASE.json",
                strategy_path=root / "ROUND_STRATEGY.json",
                results_root=root / "results",
                output_path=output_path,
            )
            saved = json.loads(output_path.read_text(encoding="utf-8"))

            self.assertTrue(output_path.exists())
            self.assertEqual(saved["total_rounds"], result["total_rounds"])

    def test_detects_completed_capabilities_from_rounds_and_summaries(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_json(
                root / "queue.json",
                {
                    "rounds": [
                        {"id": "ROUND-SYS-005", "status": "accepted"},
                        {"id": "ROUND-SYS-014", "status": "accepted"},
                    ]
                },
            )
            summary = root / "results" / "ROUND-AUTO-001" / "ROUND_SUMMARY.md"
            summary.parent.mkdir(parents=True, exist_ok=True)
            summary.write_text("Goal to round generator and task results are stable.", encoding="utf-8")

            result = track_project_progress(
                queue_path=root / "queue.json",
                phase_path=root / "CURRENT_PHASE.json",
                strategy_path=root / "ROUND_STRATEGY.json",
                results_root=root / "results",
                output_path=root / "PROJECT_PROGRESS.json",
            )

            self.assertIn("local_safe_executor", result["completed_capabilities"])
            self.assertIn("self_healing", result["completed_capabilities"])
            self.assertIn("goal_to_round_generator", result["completed_capabilities"])

    def test_prefers_project_workspace_paths_when_context_exists(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            project_root = root / "workbench_projects" / "workbench_self"
            write_json(root / "workbench_execution_queue" / "queue.json", {"rounds": [{"id": "LEGACY", "status": "failed"}]})
            write_json(project_root / "workbench_execution_queue" / "queue.json", {"rounds": [{"id": "PROJECT", "status": "accepted"}]})
            write_json(project_root / "runtime" / "project_state" / "CURRENT_PHASE.json", {"phase": "execution"})
            write_json(project_root / "runtime" / "project_state" / "ROUND_STRATEGY.json", {"strategy": "expansion"})
            context = {
                "project_root": str(project_root),
                "project_queue": str(project_root / "workbench_execution_queue" / "queue.json"),
                "project_results": str(project_root / "runtime" / "results"),
                "project_state": str(project_root / "runtime" / "project_state"),
            }

            result = track_project_progress(
                queue_path=root / "workbench_execution_queue" / "queue.json",
                phase_path=root / "runtime" / "project_state" / "CURRENT_PHASE.json",
                strategy_path=root / "runtime" / "project_state" / "ROUND_STRATEGY.json",
                results_root=root / "runtime" / "results",
                output_path=root / "runtime" / "project_state" / "PROJECT_PROGRESS.json",
                project_context=context,
            )

            self.assertEqual(result["accepted_rounds"], 1)
            self.assertEqual(result["failed_rounds"], 0)
            self.assertEqual(result["latest_round"]["round_id"], "PROJECT")
            self.assertTrue((project_root / "runtime" / "project_state" / "PROJECT_PROGRESS.json").exists())

    def test_falls_back_to_legacy_paths_when_project_workspace_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            missing_project_root = root / "workbench_projects" / "missing"
            write_json(root / "workbench_execution_queue" / "queue.json", {"rounds": [{"id": "LEGACY", "status": "accepted"}]})
            context = {
                "project_root": str(missing_project_root),
                "project_queue": str(missing_project_root / "workbench_execution_queue" / "queue.json"),
                "project_results": str(missing_project_root / "runtime" / "results"),
                "project_state": str(missing_project_root / "runtime" / "project_state"),
            }

            result = track_project_progress(
                queue_path=root / "workbench_execution_queue" / "queue.json",
                phase_path=root / "runtime" / "project_state" / "CURRENT_PHASE.json",
                strategy_path=root / "runtime" / "project_state" / "ROUND_STRATEGY.json",
                results_root=root / "runtime" / "results",
                output_path=root / "runtime" / "project_state" / "PROJECT_PROGRESS.json",
                project_context=context,
            )

            self.assertEqual(result["accepted_rounds"], 1)
            self.assertEqual(result["latest_round"]["round_id"], "LEGACY")
            self.assertTrue((root / "runtime" / "project_state" / "PROJECT_PROGRESS.json").exists())


if __name__ == "__main__":
    unittest.main()
