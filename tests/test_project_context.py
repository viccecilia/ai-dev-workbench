from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.project_context import DEFAULT_PROJECT_ID, get_project_context


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


class ProjectContextTests(unittest.TestCase):
    def test_defaults_to_workbench_self_when_current_project_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            context = get_project_context(
                current_project_path=root / "runtime" / "project_state" / "CURRENT_PROJECT.json",
                projects_root=root / "workbench_projects",
            )

            self.assertEqual(context["project_id"], DEFAULT_PROJECT_ID)
            self.assertTrue(context["project_runtime"].endswith("runtime"))
            self.assertTrue(context["project_queue"].endswith("workbench_execution_queue\\queue.json") or context["project_queue"].endswith("workbench_execution_queue/queue.json"))
            self.assertEqual(context["compatibility_mode"], "legacy_root")

    def test_reads_current_project_json_for_named_project(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            current = root / "runtime" / "project_state" / "CURRENT_PROJECT.json"
            write_json(current, {"project_id": "dada_platform"})

            context = get_project_context(current_project_path=current, projects_root=root / "workbench_projects")

            self.assertEqual(context["project_id"], "dada_platform")
            self.assertIn("workbench_projects", context["project_root"])
            self.assertTrue(context["project_runtime"].endswith("dada_platform\\runtime") or context["project_runtime"].endswith("dada_platform/runtime"))
            self.assertEqual(context["compatibility_mode"], "project_workspace")

    def test_returns_runtime_queue_results_and_project_state_paths(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            current = root / "runtime" / "project_state" / "CURRENT_PROJECT.json"
            write_json(current, {"project_id": "client_alpha"})

            context = get_project_context(current_project_path=current, projects_root=root / "workbench_projects")

            self.assertTrue(context["project_queue"].endswith("workbench_execution_queue\\queue.json") or context["project_queue"].endswith("workbench_execution_queue/queue.json"))
            self.assertTrue(context["project_results"].endswith("runtime\\results") or context["project_results"].endswith("runtime/results"))
            self.assertTrue(context["project_state"].endswith("runtime\\project_state") or context["project_state"].endswith("runtime/project_state"))
            self.assertTrue(context["project_goal_state"].endswith("runtime\\goal_state") or context["project_goal_state"].endswith("runtime/goal_state"))


if __name__ == "__main__":
    unittest.main()
