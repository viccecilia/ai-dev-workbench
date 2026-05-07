from __future__ import annotations

import unittest
from pathlib import Path


CONTRACT = Path(__file__).resolve().parents[1] / "docs" / "project_workspace_contract.md"


class ProjectWorkspaceContractTests(unittest.TestCase):
    def test_contract_exists(self) -> None:
        self.assertTrue(CONTRACT.exists())

    def test_standard_structure_is_documented(self) -> None:
        text = CONTRACT.read_text(encoding="utf-8")

        required_paths = [
            "workbench_projects/",
            "workbench_self/",
            "PROJECT_PROFILE.json",
            "memory/",
            "blueprint/",
            "structure/",
            "workbench_execution_queue/",
            "queue.json",
            "runtime/",
            "results/",
            "project_state/",
            "goal_state/",
            "verification/",
            "decision/",
            "iteration_loop/",
            "execution_engine/",
            "observer/",
        ]
        for path in required_paths:
            self.assertIn(path, text)

    def test_workbench_self_is_default_project(self) -> None:
        text = CONTRACT.read_text(encoding="utf-8")

        self.assertIn("The default project is", text)
        self.assertIn("workbench_projects/workbench_self/", text)
        self.assertIn('"project_id": "workbench_self"', text)

    def test_backward_compatibility_rule_is_documented(self) -> None:
        text = CONTRACT.read_text(encoding="utf-8")

        self.assertIn("Backward Compatibility Rule", text)
        self.assertIn("runtime/", text)
        self.assertIn("workbench_execution_queue/", text)


if __name__ == "__main__":
    unittest.main()
