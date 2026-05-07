from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.local_action_registry import ROOT, validate_action_package, validate_action_package_file


def base_package(action: dict) -> dict:
    return {
        "round_id": "ROUND-TEST-006",
        "task_id": "TASK-TEST-006",
        "execution_mode": "local_action",
        "actions": [action],
    }


class LocalActionRegistryTests(unittest.TestCase):
    def assert_passes(self, package: dict) -> None:
        result = validate_action_package(package)
        self.assertTrue(result["passed"], result["errors"])
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["actions_count"], 1)

    def assert_rejected_with(self, package: dict, expected: str) -> None:
        result = validate_action_package(package)
        self.assertFalse(result["passed"])
        self.assertTrue(any(expected in error for error in result["errors"]), result["errors"])

    def test_write_file_passes(self) -> None:
        self.assert_passes(
            base_package(
                {
                    "action_id": "ACTION-001",
                    "action_type": "write_file",
                    "target_path": "runtime/test_creation/round_test_006_marker.txt",
                    "content": "ok",
                }
            )
        )

    def test_append_file_passes(self) -> None:
        self.assert_passes(
            base_package(
                {
                    "action_id": "ACTION-001",
                    "action_type": "append_file",
                    "target_path": "runtime/test_creation/round_test_006_marker.txt",
                    "content": "ok",
                }
            )
        )

    def test_copy_file_passes(self) -> None:
        self.assert_passes(
            base_package(
                {
                    "action_id": "ACTION-001",
                    "action_type": "copy_file",
                    "source_path": "runtime/test_creation/source.txt",
                    "target_path": "runtime/test_creation/copied.txt",
                }
            )
        )

    def test_update_json_value_passes(self) -> None:
        self.assert_passes(
            base_package(
                {
                    "action_id": "ACTION-001",
                    "action_type": "update_json_value",
                    "target_path": "runtime/test_creation/state.json",
                    "json_path": "status",
                    "value": "passed",
                }
            )
        )

    def test_shell_command_is_rejected(self) -> None:
        self.assert_rejected_with(
            base_package({"action_id": "ACTION-001", "action_type": "shell_command", "command": "echo unsafe"}),
            "action_type shell_command is not allowed",
        )

    def test_delete_file_is_rejected(self) -> None:
        self.assert_rejected_with(
            base_package(
                {
                    "action_id": "ACTION-001",
                    "action_type": "delete_file",
                    "target_path": "runtime/test_creation/marker.txt",
                }
            ),
            "action_type delete_file is not allowed",
        )

    def test_network_request_is_rejected(self) -> None:
        self.assert_rejected_with(
            base_package({"action_id": "ACTION-001", "action_type": "network_request", "url": "https://example.com"}),
            "action_type network_request is not allowed",
        )

    def test_database_write_is_rejected(self) -> None:
        self.assert_rejected_with(
            base_package({"action_id": "ACTION-001", "action_type": "database_write", "table": "users"}),
            "action_type database_write is not allowed",
        )

    def test_scripts_path_is_rejected(self) -> None:
        self.assert_rejected_with(
            base_package(
                {
                    "action_id": "ACTION-001",
                    "action_type": "write_file",
                    "target_path": "scripts/evil.py",
                    "content": "bad",
                }
            ),
            "outside allowed scope",
        )

    def test_parent_traversal_is_rejected(self) -> None:
        self.assert_rejected_with(
            base_package(
                {
                    "action_id": "ACTION-001",
                    "action_type": "write_file",
                    "target_path": "../evil.txt",
                    "content": "bad",
                }
            ),
            "parent traversal",
        )

    def test_required_fields_are_checked(self) -> None:
        self.assert_rejected_with(
            base_package({"action_id": "ACTION-001", "action_type": "write_file", "content": "missing target"}),
            "missing required field: target_path",
        )

    def test_package_file_can_be_loaded_and_validated(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            package_path = Path(tmp) / "action_package.json"
            package_path.write_text(
                json.dumps(
                    base_package(
                        {
                            "action_id": "ACTION-001",
                            "action_type": "write_file",
                            "target_path": "runtime/test_creation/from_file.txt",
                            "content": "ok",
                        }
                    )
                ),
                encoding="utf-8",
            )

            result = validate_action_package_file(package_path)

            self.assertTrue(result["passed"])
            self.assertEqual(result["actions_count"], 1)

    def test_absolute_path_inside_allowed_scope_passes(self) -> None:
        self.assert_passes(
            base_package(
                {
                    "action_id": "ACTION-001",
                    "action_type": "write_file",
                    "target_path": str(ROOT / "runtime" / "test_creation" / "absolute.txt"),
                    "content": "ok",
                }
            )
        )


if __name__ == "__main__":
    unittest.main()
