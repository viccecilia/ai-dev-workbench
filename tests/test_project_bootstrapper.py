from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.project_bootstrapper import bootstrap_project


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


class ProjectBootstrapperTests(unittest.TestCase):
    def test_creates_workbench_self_and_standard_dirs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_json(root / "runtime" / "project_state" / "PROJECT_PROGRESS.json", {"total_rounds": 1})
            write_json(root / "workbench_execution_queue" / "queue.json", {"rounds": []})

            result = bootstrap_project(
                projects_root=root / "workbench_projects",
                source_runtime=root / "runtime",
                source_queue=root / "workbench_execution_queue" / "queue.json",
            )
            project_root = root / "workbench_projects" / "workbench_self"

            self.assertEqual(result["project_id"], "workbench_self")
            self.assertTrue((project_root / "PROJECT_PROFILE.json").exists())
            for relative in [
                "memory/blueprint",
                "memory/structure",
                "workbench_execution_queue",
                "runtime/results",
                "runtime/project_state",
                "runtime/goal_state",
                "runtime/verification",
                "runtime/decision",
                "runtime/iteration_loop",
                "runtime/execution_engine",
                "runtime/observer",
            ]:
                self.assertTrue((project_root / relative).exists(), relative)

    def test_copies_current_project_state_and_queue(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source_state = root / "runtime" / "project_state"
            write_json(source_state / "PROJECT_PROGRESS.json", {"total_rounds": 3})
            (source_state / "PROJECT_BLUEPRINT_STATUS.md").write_text("# Blueprint", encoding="utf-8")
            write_json(source_state / "CURRENT_PHASE.json", {"phase": "stabilization"})
            write_json(source_state / "ROUND_STRATEGY.json", {"strategy": "expansion_safe"})
            write_json(root / "workbench_execution_queue" / "queue.json", {"rounds": [{"id": "ROUND-A"}]})

            bootstrap_project(
                projects_root=root / "workbench_projects",
                source_runtime=root / "runtime",
                source_queue=root / "workbench_execution_queue" / "queue.json",
            )
            project_root = root / "workbench_projects" / "workbench_self"

            copied_progress = json.loads((project_root / "runtime" / "project_state" / "PROJECT_PROGRESS.json").read_text(encoding="utf-8"))
            copied_queue = json.loads((project_root / "workbench_execution_queue" / "queue.json").read_text(encoding="utf-8"))

            self.assertEqual(copied_progress["total_rounds"], 3)
            self.assertEqual(copied_queue["rounds"][0]["id"], "ROUND-A")
            self.assertTrue((project_root / "runtime" / "project_state" / "PROJECT_BLUEPRINT_STATUS.md").exists())
            self.assertTrue((project_root / "runtime" / "project_state" / "CURRENT_PHASE.json").exists())
            self.assertTrue((project_root / "runtime" / "project_state" / "ROUND_STRATEGY.json").exists())

    def test_copies_latest_results_without_deleting_sources(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_json(root / "workbench_execution_queue" / "queue.json", {"rounds": []})
            for round_id in ["ROUND-AUTO-001", "ROUND-AUTO-002", "ROUND-AUTO-003"]:
                write_json(root / "runtime" / "results" / round_id / "RESULT.json", {"round_id": round_id})

            result = bootstrap_project(
                projects_root=root / "workbench_projects",
                source_runtime=root / "runtime",
                source_queue=root / "workbench_execution_queue" / "queue.json",
                latest_results_limit=2,
            )
            project_results = root / "workbench_projects" / "workbench_self" / "runtime" / "results"

            self.assertTrue((project_results / "ROUND-AUTO-002" / "RESULT.json").exists())
            self.assertTrue((project_results / "ROUND-AUTO-003" / "RESULT.json").exists())
            self.assertTrue((root / "runtime" / "results" / "ROUND-AUTO-001" / "RESULT.json").exists())
            self.assertTrue((root / "workbench_execution_queue" / "queue.json").exists())
            self.assertTrue(result["source_runtime_preserved"])
            self.assertTrue(result["source_queue_preserved"])

    def test_existing_project_files_are_not_overwritten_by_default(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_json(root / "workbench_execution_queue" / "queue.json", {"rounds": [{"id": "SOURCE"}]})
            write_json(root / "runtime" / "results" / "ROUND-AUTO-001" / "RESULT.json", {"round_id": "source"})

            project_root = root / "workbench_projects" / "workbench_self"
            write_json(project_root / "workbench_execution_queue" / "queue.json", {"rounds": [{"id": "EXISTING"}]})
            write_json(project_root / "runtime" / "results" / "ROUND-AUTO-001" / "RESULT.json", {"round_id": "existing"})

            result = bootstrap_project(
                projects_root=root / "workbench_projects",
                source_runtime=root / "runtime",
                source_queue=root / "workbench_execution_queue" / "queue.json",
                latest_results_limit=1,
            )

            copied_queue = json.loads((project_root / "workbench_execution_queue" / "queue.json").read_text(encoding="utf-8"))
            copied_result = json.loads((project_root / "runtime" / "results" / "ROUND-AUTO-001" / "RESULT.json").read_text(encoding="utf-8"))

            self.assertEqual(copied_queue["rounds"][0]["id"], "EXISTING")
            self.assertEqual(copied_result["round_id"], "existing")
            self.assertGreaterEqual(len(result["skipped"]), 2)

    def test_overwrite_updates_existing_project_files_when_requested(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_json(root / "workbench_execution_queue" / "queue.json", {"rounds": [{"id": "SOURCE"}]})
            write_json(root / "runtime" / "results" / "ROUND-AUTO-001" / "RESULT.json", {"round_id": "source"})

            project_root = root / "workbench_projects" / "workbench_self"
            write_json(project_root / "workbench_execution_queue" / "queue.json", {"rounds": [{"id": "EXISTING"}]})
            write_json(project_root / "runtime" / "results" / "ROUND-AUTO-001" / "RESULT.json", {"round_id": "existing"})

            bootstrap_project(
                projects_root=root / "workbench_projects",
                source_runtime=root / "runtime",
                source_queue=root / "workbench_execution_queue" / "queue.json",
                latest_results_limit=1,
                overwrite=True,
            )

            copied_queue = json.loads((project_root / "workbench_execution_queue" / "queue.json").read_text(encoding="utf-8"))
            copied_result = json.loads((project_root / "runtime" / "results" / "ROUND-AUTO-001" / "RESULT.json").read_text(encoding="utf-8"))

            self.assertEqual(copied_queue["rounds"][0]["id"], "SOURCE")
            self.assertEqual(copied_result["round_id"], "source")


if __name__ == "__main__":
    unittest.main()
