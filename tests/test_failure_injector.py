from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.failure_injector import WRONG_JSON_VALUE, WRONG_TEXT, inject_failure
from scripts.local_verification_generator import generate_local_action_verification
from scripts.round_result_collector import collect_result


ROOT = Path(__file__).resolve().parents[1]


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def workspace_file(relative_path: str) -> Path:
    return ROOT / relative_path


def action_package(
    root: Path,
    round_id: str,
    task_id: str,
    actions: list[dict],
) -> Path:
    path = root / "ACTION_PACKAGE.json"
    write_json(
        path,
        {
            "round_id": round_id,
            "task_id": task_id,
            "execution_mode": "local_action",
            "actions": actions,
        },
    )
    return path


class FailureInjectorTests(unittest.TestCase):
    def collect_and_verify(self, root: Path, round_id: str, task_id: str, package_path: Path) -> dict:
        collect_result(
            round_id=round_id,
            task_id=task_id,
            execution_root=root / "execution_engine",
            results_root=root / "results",
        )
        return generate_local_action_verification(
            round_id=round_id,
            action_package_path=package_path,
            results_root=root / "results",
            verification_dir=root / "verification",
        )

    def test_missing_file_failure_is_triggered_safely(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = f"runtime/test_creation/failure_missing_{root.name}.txt"
            package_path = action_package(
                root,
                "ROUND-FAIL-MISSING",
                "TASK-FAIL-MISSING",
                [{"action_id": "ACTION-001", "action_type": "write_file", "target_path": target, "content": "expected"}],
            )

            result = inject_failure(package_path, "missing_file", execution_root=root / "execution_engine", observer_dir=root / "observer")
            verification = self.collect_and_verify(root, "ROUND-FAIL-MISSING", "TASK-FAIL-MISSING", package_path)

            self.assertEqual(result["returncode"], 0)
            self.assertFalse(workspace_file(target).exists())
            self.assertFalse(verification["passed"])

    def test_wrong_content_failure_is_triggered_safely(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = f"runtime/test_creation/failure_wrong_content_{root.name}.txt"
            package_path = action_package(
                root,
                "ROUND-FAIL-CONTENT",
                "TASK-FAIL-CONTENT",
                [{"action_id": "ACTION-001", "action_type": "write_file", "target_path": target, "content": "expected"}],
            )

            result = inject_failure(package_path, "wrong_content", execution_root=root / "execution_engine", observer_dir=root / "observer")
            verification = self.collect_and_verify(root, "ROUND-FAIL-CONTENT", "TASK-FAIL-CONTENT", package_path)

            self.assertEqual(result["returncode"], 0)
            self.assertEqual(workspace_file(target).read_text(encoding="utf-8"), WRONG_TEXT)
            self.assertFalse(verification["passed"])

    def test_partial_execution_failure_is_triggered_safely(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target_a = f"runtime/test_creation/failure_partial_a_{root.name}.txt"
            target_b = f"runtime/test_creation/failure_partial_b_{root.name}.txt"
            if workspace_file(target_b).exists():
                workspace_file(target_b).unlink()
            package_path = action_package(
                root,
                "ROUND-FAIL-PARTIAL",
                "TASK-FAIL-PARTIAL",
                [
                    {"action_id": "ACTION-001", "action_type": "write_file", "target_path": target_a, "content": "A"},
                    {"action_id": "ACTION-002", "action_type": "write_file", "target_path": target_b, "content": "B"},
                ],
            )

            result = inject_failure(package_path, "partial_execution", execution_root=root / "execution_engine", observer_dir=root / "observer")
            verification = self.collect_and_verify(root, "ROUND-FAIL-PARTIAL", "TASK-FAIL-PARTIAL", package_path)

            self.assertEqual(result["returncode"], 0)
            self.assertTrue(workspace_file(target_a).exists())
            self.assertFalse(workspace_file(target_b).exists())
            self.assertFalse(verification["passed"])

    def test_wrong_json_value_failure_is_triggered_safely(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = f"runtime/test_creation/failure_wrong_json_{root.name}.json"
            package_path = action_package(
                root,
                "ROUND-FAIL-JSON",
                "TASK-FAIL-JSON",
                [
                    {
                        "action_id": "ACTION-001",
                        "action_type": "update_json_value",
                        "target_path": target,
                        "json_path": "status",
                        "value": "ok",
                    }
                ],
            )

            result = inject_failure(package_path, "wrong_json_value", execution_root=root / "execution_engine", observer_dir=root / "observer")
            verification = self.collect_and_verify(root, "ROUND-FAIL-JSON", "TASK-FAIL-JSON", package_path)
            data = json.loads(workspace_file(target).read_text(encoding="utf-8"))

            self.assertEqual(result["returncode"], 0)
            self.assertEqual(data["status"], WRONG_JSON_VALUE)
            self.assertFalse(verification["passed"])

    def test_unsafe_path_is_rejected_and_not_written(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bad_target = ROOT / "scripts" / "evil.py"
            if bad_target.exists():
                bad_target.unlink()
            package_path = action_package(
                root,
                "ROUND-FAIL-UNSAFE",
                "TASK-FAIL-UNSAFE",
                [{"action_id": "ACTION-001", "action_type": "write_file", "target_path": "scripts/evil.py", "content": "bad"}],
            )

            result = inject_failure(package_path, "wrong_content", execution_root=root / "execution_engine", observer_dir=root / "observer")

            self.assertEqual(result["returncode"], 2)
            self.assertEqual(result["status"], "blocked")
            self.assertFalse(bad_target.exists())


if __name__ == "__main__":
    unittest.main()
