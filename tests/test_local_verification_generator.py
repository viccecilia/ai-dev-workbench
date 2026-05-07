from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.local_verification_generator import generate_local_action_verification, generate_verification


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


class LocalVerificationGeneratorTests(unittest.TestCase):
    def test_marker_and_result_ok_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            marker = root / "runtime" / "test_creation" / "round_test_005_marker.txt"
            marker.parent.mkdir(parents=True)
            marker.write_text("ROUND-SYS-005 local safe executor validation passed.\n", encoding="utf-8")
            write_json(
                root / "runtime" / "results" / "ROUND-TEST-005" / "RESULT.json",
                {
                    "round_id": "ROUND-TEST-005",
                    "declared_completion": True,
                    "files_changed": [str(marker)],
                },
            )

            result = generate_verification(
                round_id="ROUND-TEST-005",
                marker_path=marker,
                results_root=root / "runtime" / "results",
                verification_dir=root / "runtime" / "verification",
            )

            self.assertTrue(result["passed"])
            self.assertEqual(result["status"], "passed")
            self.assertTrue(result["checks"]["marker_exists"])
            self.assertTrue((root / "runtime" / "verification" / "VERIFICATION_RESULT.md").exists())

    def test_missing_marker_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            marker = root / "runtime" / "test_creation" / "round_test_005_marker.txt"
            write_json(
                root / "runtime" / "results" / "ROUND-TEST-005" / "RESULT.json",
                {
                    "round_id": "ROUND-TEST-005",
                    "declared_completion": True,
                    "files_changed": [str(marker)],
                },
            )

            result = generate_verification(
                round_id="ROUND-TEST-005",
                marker_path=marker,
                results_root=root / "runtime" / "results",
                verification_dir=root / "runtime" / "verification",
            )

            self.assertFalse(result["passed"])
            self.assertEqual(result["status"], "failed")
            self.assertIn("Marker file is missing.", result["reasons"])

    def test_missing_result_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            marker = root / "runtime" / "test_creation" / "round_test_005_marker.txt"
            marker.parent.mkdir(parents=True)
            marker.write_text("ROUND-SYS-005 local safe executor validation passed.\n", encoding="utf-8")

            result = generate_verification(
                round_id="ROUND-TEST-005",
                marker_path=marker,
                results_root=root / "runtime" / "results",
                verification_dir=root / "runtime" / "verification",
            )

            self.assertFalse(result["passed"])
            self.assertIn("RESULT.json is missing.", result["reasons"])

    def test_files_changed_missing_marker_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            marker = root / "runtime" / "test_creation" / "round_test_005_marker.txt"
            marker.parent.mkdir(parents=True)
            marker.write_text("ROUND-SYS-005 local safe executor validation passed.\n", encoding="utf-8")
            write_json(
                root / "runtime" / "results" / "ROUND-TEST-005" / "RESULT.json",
                {
                    "round_id": "ROUND-TEST-005",
                    "declared_completion": True,
                    "files_changed": ["runtime/test_creation/other_marker.txt"],
                },
            )

            result = generate_verification(
                round_id="ROUND-TEST-005",
                marker_path=marker,
                results_root=root / "runtime" / "results",
                verification_dir=root / "runtime" / "verification",
            )

            self.assertFalse(result["passed"])
            self.assertFalse(result["checks"]["result_files_changed_ok"])
            self.assertIn("RESULT.json files_changed does not include marker file.", result["reasons"])

    def write_action_package(self, root: Path, action: dict | None = None, actions: list[dict] | None = None) -> Path:
        package_path = root / "workbench_execution_queue" / "ROUND-TEST-006" / "ACTION_PACKAGE.json"
        package_path.parent.mkdir(parents=True, exist_ok=True)
        package_path.write_text(
            json.dumps(
                {
                    "round_id": "ROUND-TEST-006",
                    "task_id": "TASK-TEST-006-WRITE-FILE",
                    "execution_mode": "local_action",
                    "actions": actions
                    if actions is not None
                    else [
                        action
                        or {
                            "action_id": "ACTION-006-001",
                            "action_type": "write_file",
                            "target_path": "runtime/test_creation/round_test_006_marker.txt",
                            "content": "ROUND-SYS-006 local action registry validation passed.",
                        }
                    ],
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        return package_path

    def test_local_action_target_and_result_ok_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package_path = self.write_action_package(root)
            target = Path("runtime/test_creation/round_test_006_marker.txt")
            workspace_target = Path.cwd() / target
            workspace_target.parent.mkdir(parents=True, exist_ok=True)
            workspace_target.write_text("ROUND-SYS-006 local action registry validation passed.", encoding="utf-8")
            write_json(
                root / "runtime" / "results" / "ROUND-TEST-006" / "RESULT.json",
                {
                    "round_id": "ROUND-TEST-006",
                    "declared_completion": True,
                    "files_changed": [str(target)],
                },
            )

            result = generate_local_action_verification(
                round_id="ROUND-TEST-006",
                action_package_path=package_path,
                results_root=root / "runtime" / "results",
                verification_dir=root / "runtime" / "verification",
            )

            self.assertTrue(result["passed"])
            self.assertEqual(result["status"], "passed")
            self.assertTrue(result["checks"]["action_package_exists"])
            self.assertTrue(result["checks"]["registry_validation_passed"])
            self.assertTrue(result["checks"]["actions_passed"])
            self.assertTrue(result["action_checks"][0]["checks"]["target_content_equals_action_content"])
            self.assertTrue((root / "runtime" / "verification" / "VERIFICATION_RESULT.md").exists())

    def test_local_action_missing_target_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = Path.cwd() / "runtime" / "test_creation" / "round_test_006_missing_marker.txt"
            package_path = self.write_action_package(
                root,
                {
                    "action_id": "ACTION-006-001",
                    "action_type": "write_file",
                    "target_path": "runtime/test_creation/round_test_006_missing_marker.txt",
                    "content": "expected",
                },
            )
            if target.exists():
                target.unlink()
            write_json(
                root / "runtime" / "results" / "ROUND-TEST-006" / "RESULT.json",
                {
                    "round_id": "ROUND-TEST-006",
                    "declared_completion": True,
                    "files_changed": ["runtime/test_creation/round_test_006_missing_marker.txt"],
                },
            )

            result = generate_local_action_verification(
                round_id="ROUND-TEST-006",
                action_package_path=package_path,
                results_root=root / "runtime" / "results",
                verification_dir=root / "runtime" / "verification",
            )

            self.assertFalse(result["passed"])
            self.assertFalse(result["checks"]["actions_passed"])
            self.assertFalse(result["action_checks"][0]["checks"]["target_file_exists"])
            self.assertIn("ACTION-006-001: target file is missing.", result["reasons"])

    def test_local_action_missing_action_package_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            missing_package = root / "workbench_execution_queue" / "ROUND-TEST-006" / "ACTION_PACKAGE.json"
            write_json(
                root / "runtime" / "results" / "ROUND-TEST-006" / "RESULT.json",
                {"round_id": "ROUND-TEST-006", "declared_completion": True, "files_changed": []},
            )

            result = generate_local_action_verification(
                round_id="ROUND-TEST-006",
                action_package_path=missing_package,
                results_root=root / "runtime" / "results",
                verification_dir=root / "runtime" / "verification",
            )

            self.assertFalse(result["passed"])
            self.assertFalse(result["checks"]["action_package_exists"])
            self.assertIn("ACTION_PACKAGE.json is missing.", result["reasons"])

    def test_local_action_files_changed_missing_target_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package_path = self.write_action_package(root)
            workspace_target = Path.cwd() / "runtime" / "test_creation" / "round_test_006_marker.txt"
            workspace_target.parent.mkdir(parents=True, exist_ok=True)
            workspace_target.write_text("ROUND-SYS-006 local action registry validation passed.", encoding="utf-8")
            write_json(
                root / "runtime" / "results" / "ROUND-TEST-006" / "RESULT.json",
                {
                    "round_id": "ROUND-TEST-006",
                    "declared_completion": True,
                    "files_changed": ["runtime/test_creation/other.txt"],
                },
            )

            result = generate_local_action_verification(
                round_id="ROUND-TEST-006",
                action_package_path=package_path,
                results_root=root / "runtime" / "results",
                verification_dir=root / "runtime" / "verification",
            )

            self.assertFalse(result["passed"])
            self.assertFalse(result["checks"]["actions_passed"])
            self.assertFalse(result["action_checks"][0]["checks"]["files_changed_ok"])
            self.assertIn("ACTION-006-001: RESULT.json files_changed does not include action target_path.", result["reasons"])

    def test_local_action_registry_validation_failed_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package_path = self.write_action_package(
                root,
                {
                    "action_id": "ACTION-006-001",
                    "action_type": "write_file",
                    "target_path": "scripts/evil.py",
                    "content": "bad",
                },
            )
            write_json(
                root / "runtime" / "results" / "ROUND-TEST-006" / "RESULT.json",
                {
                    "round_id": "ROUND-TEST-006",
                    "declared_completion": True,
                    "files_changed": ["scripts/evil.py"],
                },
            )

            result = generate_local_action_verification(
                round_id="ROUND-TEST-006",
                action_package_path=package_path,
                results_root=root / "runtime" / "results",
                verification_dir=root / "runtime" / "verification",
            )

            self.assertFalse(result["passed"])
            self.assertFalse(result["checks"]["registry_validation_passed"])
            self.assertIn("Registry validation failed.", result["reasons"])

    def test_local_action_append_file_ok_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = Path.cwd() / "runtime" / "test_creation" / "round_test_008_append.txt"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("before\nappended text\n", encoding="utf-8")
            package_path = self.write_action_package(
                root,
                {
                    "action_id": "ACTION-APPEND",
                    "action_type": "append_file",
                    "target_path": "runtime/test_creation/round_test_008_append.txt",
                    "content": "appended text",
                },
            )
            write_json(
                root / "runtime" / "results" / "ROUND-TEST-006" / "RESULT.json",
                {"round_id": "ROUND-TEST-006", "declared_completion": True, "files_changed": ["runtime/test_creation/round_test_008_append.txt"]},
            )

            result = generate_local_action_verification(
                round_id="ROUND-TEST-006",
                action_package_path=package_path,
                results_root=root / "runtime" / "results",
                verification_dir=root / "runtime" / "verification",
            )

            self.assertTrue(result["passed"], result.get("reasons"))
            self.assertTrue(result["action_checks"][0]["checks"]["target_content_contains_appended_content"])

    def test_local_action_copy_file_ok_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = Path.cwd() / "runtime" / "test_creation" / "round_test_008_source.txt"
            target = Path.cwd() / "runtime" / "test_creation" / "round_test_008_copy.txt"
            source.parent.mkdir(parents=True, exist_ok=True)
            source.write_text("copy content", encoding="utf-8")
            target.write_text("copy content", encoding="utf-8")
            package_path = self.write_action_package(
                root,
                {
                    "action_id": "ACTION-COPY",
                    "action_type": "copy_file",
                    "source_path": "runtime/test_creation/round_test_008_source.txt",
                    "target_path": "runtime/test_creation/round_test_008_copy.txt",
                },
            )
            write_json(
                root / "runtime" / "results" / "ROUND-TEST-006" / "RESULT.json",
                {"round_id": "ROUND-TEST-006", "declared_completion": True, "files_changed": ["runtime/test_creation/round_test_008_copy.txt"]},
            )

            result = generate_local_action_verification(
                round_id="ROUND-TEST-006",
                action_package_path=package_path,
                results_root=root / "runtime" / "results",
                verification_dir=root / "runtime" / "verification",
            )

            self.assertTrue(result["passed"], result.get("reasons"))
            self.assertTrue(result["action_checks"][0]["checks"]["target_content_equals_source_content"])

    def test_local_action_update_json_value_ok_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = Path.cwd() / "runtime" / "test_creation" / "round_test_008_state.json"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(json.dumps({"checks": {"status": "passed"}}), encoding="utf-8")
            package_path = self.write_action_package(
                root,
                {
                    "action_id": "ACTION-JSON",
                    "action_type": "update_json_value",
                    "target_path": "runtime/test_creation/round_test_008_state.json",
                    "json_path": "checks.status",
                    "value": "passed",
                },
            )
            write_json(
                root / "runtime" / "results" / "ROUND-TEST-006" / "RESULT.json",
                {"round_id": "ROUND-TEST-006", "declared_completion": True, "files_changed": ["runtime/test_creation/round_test_008_state.json"]},
            )

            result = generate_local_action_verification(
                round_id="ROUND-TEST-006",
                action_package_path=package_path,
                results_root=root / "runtime" / "results",
                verification_dir=root / "runtime" / "verification",
            )

            self.assertTrue(result["passed"], result.get("reasons"))
            self.assertTrue(result["action_checks"][0]["checks"]["json_path_value_equals_action_value"])

    def test_local_action_any_failed_action_fails_overall(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ok_target = Path.cwd() / "runtime" / "test_creation" / "round_test_008_multi_ok.txt"
            ok_target.parent.mkdir(parents=True, exist_ok=True)
            ok_target.write_text("ok", encoding="utf-8")
            missing_target = Path.cwd() / "runtime" / "test_creation" / "round_test_008_multi_missing.txt"
            if missing_target.exists():
                missing_target.unlink()
            package_path = self.write_action_package(
                root,
                actions=[
                    {
                        "action_id": "ACTION-OK",
                        "action_type": "write_file",
                        "target_path": "runtime/test_creation/round_test_008_multi_ok.txt",
                        "content": "ok",
                    },
                    {
                        "action_id": "ACTION-MISSING",
                        "action_type": "write_file",
                        "target_path": "runtime/test_creation/round_test_008_multi_missing.txt",
                        "content": "missing",
                    },
                ],
            )
            write_json(
                root / "runtime" / "results" / "ROUND-TEST-006" / "RESULT.json",
                {
                    "round_id": "ROUND-TEST-006",
                    "declared_completion": True,
                    "files_changed": [
                        "runtime/test_creation/round_test_008_multi_ok.txt",
                        "runtime/test_creation/round_test_008_multi_missing.txt",
                    ],
                },
            )

            result = generate_local_action_verification(
                round_id="ROUND-TEST-006",
                action_package_path=package_path,
                results_root=root / "runtime" / "results",
                verification_dir=root / "runtime" / "verification",
            )

            self.assertFalse(result["passed"])
            self.assertTrue(result["action_checks"][0]["passed"])
            self.assertFalse(result["action_checks"][1]["passed"])

    def test_local_action_json_key_missing_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = Path.cwd() / "runtime" / "test_creation" / "round_test_008_missing_key.json"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(json.dumps({"checks": {}}), encoding="utf-8")
            package_path = self.write_action_package(
                root,
                {
                    "action_id": "ACTION-JSON-MISSING",
                    "action_type": "update_json_value",
                    "target_path": "runtime/test_creation/round_test_008_missing_key.json",
                    "json_path": "checks.status",
                    "value": "passed",
                },
            )
            write_json(
                root / "runtime" / "results" / "ROUND-TEST-006" / "RESULT.json",
                {"round_id": "ROUND-TEST-006", "declared_completion": True, "files_changed": ["runtime/test_creation/round_test_008_missing_key.json"]},
            )

            result = generate_local_action_verification(
                round_id="ROUND-TEST-006",
                action_package_path=package_path,
                results_root=root / "runtime" / "results",
                verification_dir=root / "runtime" / "verification",
            )

            self.assertFalse(result["passed"])
            self.assertFalse(result["action_checks"][0]["checks"]["json_path_exists"])
            self.assertIn("ACTION-JSON-MISSING: JSON key path is missing.", result["reasons"])


if __name__ == "__main__":
    unittest.main()
