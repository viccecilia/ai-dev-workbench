from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.local_action_executor import ROOT, execute_local_action_package


def package_for(action: dict) -> dict:
    return {
        "round_id": "ROUND-TEST-006",
        "task_id": "TASK-TEST-006-ACTION",
        "execution_mode": "local_action",
        "actions": [action],
    }


class LocalActionExecutorTests(unittest.TestCase):
    def write_package(self, root: Path, package: dict) -> Path:
        package_path = root / "action_package.json"
        package_path.write_text(json.dumps(package, ensure_ascii=False, indent=2), encoding="utf-8")
        return package_path

    def test_write_file_creates_file_and_artifacts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target_name = f"round_test_006_write_{root.name}.txt"
            target = ROOT / "runtime" / "test_creation" / target_name
            package_path = self.write_package(
                root,
                package_for(
                    {
                        "action_id": "ACTION-001",
                        "action_type": "write_file",
                        "target_path": f"runtime/test_creation/{target_name}",
                        "content": "created by local action executor",
                    }
                ),
            )

            result = execute_local_action_package(
                package_path,
                execution_root=root / "execution_engine",
                observer_dir=root / "observer",
            )

            self.assertEqual(result["status"], "success")
            self.assertTrue(result["declared_completion"])
            self.assertEqual(result["actions_executed"], ["ACTION-001"])
            self.assertTrue(target.exists())
            self.assertEqual(target.read_text(encoding="utf-8"), "created by local action executor")
            self.assertTrue((root / "execution_engine" / "TASK-TEST-006-ACTION" / "execution_engine_result.json").exists())
            self.assertTrue((root / "execution_engine" / "TASK-TEST-006-ACTION" / "ACTION_APPLY_RESULT.json").exists())

    def test_append_file_appends_content(self) -> None:
        target = ROOT / "runtime" / "test_creation" / "round_test_006_append.txt"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("first\n", encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package_path = self.write_package(
                root,
                package_for(
                    {
                        "action_id": "ACTION-001",
                        "action_type": "append_file",
                        "target_path": "runtime/test_creation/round_test_006_append.txt",
                        "content": "second\n",
                    }
                ),
            )

            result = execute_local_action_package(package_path, execution_root=root / "execution_engine")

            self.assertEqual(result["status"], "success")
            self.assertEqual(target.read_text(encoding="utf-8"), "first\nsecond\n")

    def test_copy_file_copies_content(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source_name = f"round_test_006_source_{root.name}.txt"
            target_name = f"round_test_006_copy_{root.name}.txt"
            source = ROOT / "runtime" / "test_creation" / source_name
            target = ROOT / "runtime" / "test_creation" / target_name
            source.parent.mkdir(parents=True, exist_ok=True)
            source.write_text("copy me", encoding="utf-8")
            package_path = self.write_package(
                root,
                package_for(
                    {
                        "action_id": "ACTION-001",
                        "action_type": "copy_file",
                        "source_path": f"runtime/test_creation/{source_name}",
                        "target_path": f"runtime/test_creation/{target_name}",
                    }
                ),
            )

            result = execute_local_action_package(package_path, execution_root=root / "execution_engine")

            self.assertEqual(result["status"], "success")
            self.assertEqual(target.read_text(encoding="utf-8"), "copy me")

    def test_update_json_value_updates_nested_key(self) -> None:
        target = ROOT / "runtime" / "test_creation" / "round_test_006_state.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps({"checks": {"existing": True}}), encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package_path = self.write_package(
                root,
                package_for(
                    {
                        "action_id": "ACTION-001",
                        "action_type": "update_json_value",
                        "target_path": "runtime/test_creation/round_test_006_state.json",
                        "json_path": "checks.status",
                        "value": "passed",
                    }
                ),
            )

            result = execute_local_action_package(package_path, execution_root=root / "execution_engine")
            data = json.loads(target.read_text(encoding="utf-8"))

            self.assertEqual(result["status"], "success")
            self.assertTrue(data["checks"]["existing"])
            self.assertEqual(data["checks"]["status"], "passed")

    def test_illegal_action_does_not_execute(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = ROOT / "runtime" / "test_creation" / "should_not_exist_shell.txt"
            if target.exists():
                target.unlink()
            package_path = self.write_package(
                root,
                package_for(
                    {
                        "action_id": "ACTION-001",
                        "action_type": "shell_command",
                        "target_path": "runtime/test_creation/should_not_exist_shell.txt",
                        "command": "echo unsafe",
                    }
                ),
            )

            result = execute_local_action_package(package_path, execution_root=root / "execution_engine")

            self.assertEqual(result["status"], "blocked")
            self.assertFalse(result["declared_completion"])
            self.assertIn("action validation failed", result["known_risks"])
            self.assertFalse(target.exists())

    def test_illegal_path_does_not_execute(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            blocked = ROOT / "scripts" / "evil.py"
            if blocked.exists():
                blocked.unlink()
            package_path = self.write_package(
                root,
                package_for(
                    {
                        "action_id": "ACTION-001",
                        "action_type": "write_file",
                        "target_path": "scripts/evil.py",
                        "content": "bad",
                    }
                ),
            )

            result = execute_local_action_package(package_path, execution_root=root / "execution_engine")

            self.assertEqual(result["status"], "blocked")
            self.assertFalse(blocked.exists())

    def test_blocked_result_writes_execution_artifacts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package_path = self.write_package(
                root,
                package_for({"action_id": "ACTION-001", "action_type": "delete_file", "target_path": "runtime/test_creation/x.txt"}),
            )

            result = execute_local_action_package(package_path, execution_root=root / "execution_engine")
            task_dir = root / "execution_engine" / "TASK-TEST-006-ACTION"
            engine_result = json.loads((task_dir / "execution_engine_result.json").read_text(encoding="utf-8"))
            action_result = json.loads((task_dir / "ACTION_APPLY_RESULT.json").read_text(encoding="utf-8"))

            self.assertEqual(result["status"], "blocked")
            self.assertEqual(engine_result["status"], "blocked")
            self.assertEqual(action_result["files_changed"], [])


if __name__ == "__main__":
    unittest.main()
