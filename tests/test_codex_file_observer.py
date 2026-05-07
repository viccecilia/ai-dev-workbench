from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from scripts.codex_file_observer import write_after_changes, write_before_snapshot


class CodexFileObserverTests(unittest.TestCase):
    def test_snapshot_and_after_scan_detect_created_modified_deleted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            codex_tasks = root / "runtime" / "codex_tasks"
            scripts_dir = root / "scripts"
            tests_dir = root / "tests"
            scripts_dir.mkdir(parents=True)
            tests_dir.mkdir(parents=True)
            modified = scripts_dir / "execution_score.py"
            deleted = tests_dir / "old_test.py"
            modified.write_text("before", encoding="utf-8")
            deleted.write_text("delete me", encoding="utf-8")
            allowed = codex_tasks / "ROUND-CODEX" / "CODEX_ALLOWED_SCOPE.md"
            allowed.parent.mkdir(parents=True)
            allowed.write_text("- `runtime/test_creation/`\n", encoding="utf-8")

            before = write_before_snapshot("ROUND-CODEX", root=root, codex_task_root=codex_tasks)
            modified.write_text("after", encoding="utf-8")
            deleted.unlink()
            created = tests_dir / "test_execution_score.py"
            created.write_text("created", encoding="utf-8")
            runtime_file = root / "runtime" / "iteration_loop" / "UI_RUNNER_STATE.json"
            runtime_file.parent.mkdir(parents=True)
            runtime_file.write_text("{}", encoding="utf-8")
            task_file = root / "runtime" / "test_creation" / "codex_test_marker.txt"
            task_file.parent.mkdir(parents=True)
            task_file.write_text("created by codex", encoding="utf-8")
            (codex_tasks / "ROUND-CODEX" / "codex_output").mkdir(parents=True)
            (codex_tasks / "ROUND-CODEX" / "codex_output" / "RESULT.json").write_text("{}", encoding="utf-8")

            result = write_after_changes("ROUND-CODEX", root=root, codex_task_root=codex_tasks)

            self.assertTrue(Path(before["path"]).exists())
            self.assertIn("scripts/execution_score.py", before["files"])
            self.assertIn("tests/old_test.py", before["files"])
            self.assertEqual(result["round_id"], "ROUND-CODEX")
            self.assertIn("tests/test_execution_score.py", result["created_files"])
            self.assertIn("scripts/execution_score.py", result["modified_files"])
            self.assertIn("tests/old_test.py", result["deleted_files"])
            self.assertNotIn("runtime/codex_tasks/ROUND-CODEX/codex_output/RESULT.json", result["changed_files"])
            self.assertEqual(result["task_changed_files"], ["runtime/test_creation/codex_test_marker.txt"])
            self.assertEqual(result["workbench_runtime_files"], ["runtime/iteration_loop/UI_RUNNER_STATE.json"])
            self.assertIn("scripts/execution_score.py", result["external_workspace_changes"])
            self.assertIn("tests/test_execution_score.py", result["external_workspace_changes"])
            self.assertEqual(result["raw_changed_files"], result["changed_files"])


if __name__ == "__main__":
    unittest.main()
