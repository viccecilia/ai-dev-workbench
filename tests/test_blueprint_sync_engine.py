from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.blueprint_sync_engine import sync_blueprint_status


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def write_summary(root: Path, round_id: str, text: str) -> None:
    path = root / "results" / round_id / "ROUND_SUMMARY.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def base_progress() -> dict:
    return {
        "total_rounds": 3,
        "accepted_rounds": 2,
        "failed_rounds": 0,
        "blocked_rounds": 0,
        "ready_rounds": 1,
        "running_rounds": 0,
        "current_phase": "stabilization",
        "current_phase_confidence": "high",
        "current_strategy": "polish",
        "current_strategy_round_type": "POLISH_ROUND",
        "latest_round": {
            "round_id": "ROUND-AUTO-003",
            "status": "ready",
            "task_id": "TASK-AUTO-003",
            "execution_mode": "local_action",
        },
        "completed_capabilities": ["goal_to_round_generator"],
        "current_focus": "polish stable behavior",
    }


class BlueprintSyncEngineTests(unittest.TestCase):
    def test_summarizes_capability_progress_from_round_summaries(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            progress_path = root / "PROJECT_PROGRESS.json"
            output_path = root / "PROJECT_BLUEPRINT_STATUS.md"
            write_json(progress_path, base_progress())
            write_summary(root, "ROUND-A", "ACTION_PACKAGE registry validation and VERIFICATION_RESULT passed.")

            result = sync_blueprint_status(
                progress_path=progress_path,
                results_root=root / "results",
                output_path=output_path,
            )
            text = output_path.read_text(encoding="utf-8")

            self.assertEqual(result["status"], "blueprint_status_generated")
            self.assertIn("Goal to round generator", text)
            self.assertIn("Local action registry and executor", text)
            self.assertIn("General local action verification", text)

    def test_generates_project_blueprint_status_markdown(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            output_path = root / "PROJECT_BLUEPRINT_STATUS.md"
            write_json(root / "PROJECT_PROGRESS.json", base_progress())

            sync_blueprint_status(
                progress_path=root / "PROJECT_PROGRESS.json",
                results_root=root / "results",
                output_path=output_path,
            )

            self.assertTrue(output_path.exists())
            self.assertIn("# Project Blueprint Status", output_path.read_text(encoding="utf-8"))

    def test_marks_current_phase(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            progress = base_progress()
            progress["current_phase"] = "execution"
            progress["current_strategy"] = "expansion"
            write_json(root / "PROJECT_PROGRESS.json", progress)

            sync_blueprint_status(
                progress_path=root / "PROJECT_PROGRESS.json",
                results_root=root / "results",
                output_path=root / "PROJECT_BLUEPRINT_STATUS.md",
            )
            text = (root / "PROJECT_BLUEPRINT_STATUS.md").read_text(encoding="utf-8")

            self.assertIn("phase: `execution`", text)
            self.assertIn("strategy: `expansion`", text)

    def test_outputs_next_recommendation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            progress = base_progress()
            progress["failed_rounds"] = 1
            write_json(root / "PROJECT_PROGRESS.json", progress)

            result = sync_blueprint_status(
                progress_path=root / "PROJECT_PROGRESS.json",
                results_root=root / "results",
                output_path=root / "PROJECT_BLUEPRINT_STATUS.md",
            )
            text = (root / "PROJECT_BLUEPRINT_STATUS.md").read_text(encoding="utf-8")

            self.assertEqual(result["next_recommendation"]["decision"], "fix")
            self.assertIn("decision: `fix`", text)
            self.assertIn("Failed rounds exist", text)

    def test_prefers_project_workspace_paths_when_context_exists(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            project_root = root / "workbench_projects" / "workbench_self"
            legacy_progress = base_progress()
            legacy_progress["current_phase"] = "execution"
            project_progress = base_progress()
            project_progress["current_phase"] = "stabilization"
            write_json(root / "runtime" / "project_state" / "PROJECT_PROGRESS.json", legacy_progress)
            write_json(project_root / "runtime" / "project_state" / "PROJECT_PROGRESS.json", project_progress)
            context = {
                "project_root": str(project_root),
                "project_results": str(project_root / "runtime" / "results"),
                "project_state": str(project_root / "runtime" / "project_state"),
            }

            sync_blueprint_status(
                progress_path=root / "runtime" / "project_state" / "PROJECT_PROGRESS.json",
                results_root=root / "runtime" / "results",
                output_path=root / "runtime" / "project_state" / "PROJECT_BLUEPRINT_STATUS.md",
                project_context=context,
            )

            project_text = (project_root / "runtime" / "project_state" / "PROJECT_BLUEPRINT_STATUS.md").read_text(encoding="utf-8")
            self.assertIn("phase: `stabilization`", project_text)
            self.assertFalse((root / "runtime" / "project_state" / "PROJECT_BLUEPRINT_STATUS.md").exists())

    def test_falls_back_to_legacy_paths_when_project_workspace_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            missing_project_root = root / "workbench_projects" / "missing"
            progress = base_progress()
            progress["current_phase"] = "execution"
            write_json(root / "runtime" / "project_state" / "PROJECT_PROGRESS.json", progress)
            context = {
                "project_root": str(missing_project_root),
                "project_results": str(missing_project_root / "runtime" / "results"),
                "project_state": str(missing_project_root / "runtime" / "project_state"),
            }

            sync_blueprint_status(
                progress_path=root / "runtime" / "project_state" / "PROJECT_PROGRESS.json",
                results_root=root / "runtime" / "results",
                output_path=root / "runtime" / "project_state" / "PROJECT_BLUEPRINT_STATUS.md",
                project_context=context,
            )

            legacy_text = (root / "runtime" / "project_state" / "PROJECT_BLUEPRINT_STATUS.md").read_text(encoding="utf-8")
            self.assertIn("phase: `execution`", legacy_text)


if __name__ == "__main__":
    unittest.main()
