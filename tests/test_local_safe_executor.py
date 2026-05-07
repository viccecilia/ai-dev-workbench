from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.local_safe_executor import ROOT, execute_local_safe


class LocalSafeExecutorTests(unittest.TestCase):
    def test_can_create_marker_and_execution_artifacts(self) -> None:
        target = ROOT / "runtime" / "test_creation" / "local_safe_executor_unit_marker.txt"

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = execute_local_safe(
                round_id="ROUND-TEST-005",
                task_id="TASK-TEST-005-MARKER-UNIT",
                output_path="runtime/test_creation/local_safe_executor_unit_marker.txt",
                content="local safe executor unit passed",
                execution_root=root / "execution_engine",
                observer_dir=root / "observer",
            )

            task_dir = root / "execution_engine" / "TASK-TEST-005-MARKER-UNIT"
            engine_result = json.loads((task_dir / "execution_engine_result.json").read_text(encoding="utf-8"))
            action_result = json.loads((task_dir / "ACTION_APPLY_RESULT.json").read_text(encoding="utf-8"))

            self.assertEqual(result["status"], "success")
            self.assertTrue(target.exists())
            self.assertEqual(target.read_text(encoding="utf-8").strip(), "local safe executor unit passed")
            self.assertEqual(engine_result["round_id"], "ROUND-TEST-005")
            self.assertEqual(engine_result["task_id"], "TASK-TEST-005-MARKER-UNIT")
            self.assertTrue(engine_result["declared_completion"])
            self.assertIn("runtime\\test_creation\\local_safe_executor_unit_marker.txt", engine_result["files_changed"])
            self.assertTrue((task_dir / "API_RESPONSE.md").exists())
            self.assertTrue((task_dir / "ACTION_APPLY_RESULT.json").exists())
            self.assertIn("runtime\\test_creation\\local_safe_executor_unit_marker.txt", action_result["files_changed"])
            self.assertFalse((root / "verification" / "VERIFICATION_RESULT.json").exists())

    def test_rejects_scripts_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaises(ValueError):
                execute_local_safe(
                    round_id="ROUND-TEST-005",
                    task_id="TASK-BLOCK-SCRIPTS",
                    output_path="scripts/evil.py",
                    execution_root=root / "execution_engine",
                    observer_dir=root / "observer",
                )

            self.assertFalse((ROOT / "scripts" / "evil.py").exists())
            self.assertFalse((root / "execution_engine" / "TASK-BLOCK-SCRIPTS").exists())

    def test_rejects_ui_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaises(ValueError):
                execute_local_safe(
                    round_id="ROUND-TEST-005",
                    task_id="TASK-BLOCK-UI",
                    output_path="ui/evil.py",
                    execution_root=root / "execution_engine",
                    observer_dir=root / "observer",
                )

            self.assertFalse((ROOT / "ui" / "evil.py").exists())
            self.assertFalse((root / "execution_engine" / "TASK-BLOCK-UI").exists())


if __name__ == "__main__":
    unittest.main()
