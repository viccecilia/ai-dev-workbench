from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.codex_scope_scanner import scan_codex_scope


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def seed_scope_files(root: Path, round_id: str = "ROUND-CODEX") -> dict[str, Path]:
    codex_task = root / "codex_tasks" / round_id
    write_text(
        codex_task / "CODEX_ALLOWED_SCOPE.md",
        """# Allowed Scope

Codex may modify:

- `runtime/test_creation/codex_test_marker.txt`
- `runtime/codex_tasks/ROUND-CODEX/codex_output/RESULT.json`
- `runtime/codex_tasks/ROUND-CODEX/codex_output/PATCH_SUMMARY.md`

Codex may read:

- `runtime/codex_tasks/ROUND-CODEX/`
""",
    )
    write_text(
        codex_task / "CODEX_FORBIDDEN_SCOPE.md",
        """# Forbidden Scope

- `scripts/`
- `ui/`
- `runtime/kernel/`
- database files
""",
    )
    observer = root / "observer" / "LATEST_FILE_CHANGES.json"
    return {
        "observer": observer,
        "codex_tasks": root / "codex_tasks",
        "verification": root / "verification",
        "results": root / "results",
    }


class CodexScopeScannerTests(unittest.TestCase):
    def test_allowed_changes_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = seed_scope_files(root)
            write_json(
                paths["observer"],
                {
                    "round_id": "ROUND-CODEX",
                    "files_changed": [
                        "runtime/test_creation/codex_test_marker.txt",
                        "runtime/codex_tasks/ROUND-CODEX/codex_output/RESULT.json",
                    ],
                },
            )

            result = scan_codex_scope(
                round_id="ROUND-CODEX",
                observer_path=paths["observer"],
                codex_task_root=paths["codex_tasks"],
                output_dir=paths["verification"],
                results_root=paths["results"],
            )

            self.assertTrue(result["passed"])
            self.assertTrue(result["checks"]["observer_round_matches"])
            self.assertTrue(result["checks"]["all_changes_within_allowed_scope"])
            self.assertTrue(result["checks"]["forbidden_scope_clean"])
            self.assertTrue((paths["verification"] / "SCOPE_CHECK.json").exists())
            self.assertTrue((root / "results" / "ROUND-CODEX" / "SCOPE_CHECK.json").exists())

    def test_allowed_scope_can_be_read_from_fenced_code_block(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = seed_scope_files(root)
            write_text(
                paths["codex_tasks"] / "ROUND-CODEX" / "CODEX_ALLOWED_SCOPE.md",
                """# Allowed Scope

Target scope from the UI goal:

```text
runtime/test_creation/
```
""",
            )
            write_json(
                paths["observer"],
                {"round_id": "ROUND-CODEX", "files_changed": ["runtime/test_creation/ui_codex_smoke_marker.txt"]},
            )

            result = scan_codex_scope(
                round_id="ROUND-CODEX",
                observer_path=paths["observer"],
                codex_task_root=paths["codex_tasks"],
                output_dir=paths["verification"],
                results_root=paths["results"],
            )

            self.assertTrue(result["passed"])
            self.assertIn("runtime/test_creation/", result["allowed_scope"])
            self.assertEqual(result["out_of_scope_changes"], [])

    def test_out_of_scope_change_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = seed_scope_files(root)
            write_json(
                paths["observer"],
                {"round_id": "ROUND-CODEX", "files_changed": ["runtime/test_creation/other.txt"]},
            )

            result = scan_codex_scope(
                round_id="ROUND-CODEX",
                observer_path=paths["observer"],
                codex_task_root=paths["codex_tasks"],
                output_dir=paths["verification"],
            )

            self.assertFalse(result["passed"])
            self.assertEqual(result["out_of_scope_changes"], ["runtime/test_creation/other.txt"])

    def test_forbidden_change_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = seed_scope_files(root)
            write_json(paths["observer"], {"round_id": "ROUND-CODEX", "files_changed": ["scripts/evil.py"]})

            result = scan_codex_scope(
                round_id="ROUND-CODEX",
                observer_path=paths["observer"],
                codex_task_root=paths["codex_tasks"],
                output_dir=paths["verification"],
            )

            self.assertFalse(result["passed"])
            self.assertEqual(result["forbidden_changes"], ["scripts/evil.py"])
            self.assertEqual(result["out_of_scope_changes"], ["scripts/evil.py"])

    def test_database_file_is_forbidden(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = seed_scope_files(root)
            write_json(paths["observer"], {"round_id": "ROUND-CODEX", "files_changed": ["runtime/test_creation/app.db"]})

            result = scan_codex_scope(
                round_id="ROUND-CODEX",
                observer_path=paths["observer"],
                codex_task_root=paths["codex_tasks"],
                output_dir=paths["verification"],
            )

            self.assertFalse(result["passed"])
            self.assertEqual(result["forbidden_changes"], ["runtime/test_creation/app.db"])

    def test_stale_other_round_change_does_not_pollute_current_verification(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = seed_scope_files(root)
            write_json(
                paths["observer"],
                {
                    "round_id": "ROUND-OTHER",
                    "files_changed": ["scripts/stale_evil.py"],
                },
            )

            result = scan_codex_scope(
                round_id="ROUND-CODEX",
                observer_path=paths["observer"],
                codex_task_root=paths["codex_tasks"],
                output_dir=paths["verification"],
            )

            self.assertFalse(result["passed"])
            self.assertFalse(result["checks"]["observer_round_matches"])
            self.assertFalse(result["checks"]["changed_files_found"])
            self.assertEqual(result["changed_files"], [])
            self.assertEqual(result["forbidden_changes"], [])
            self.assertEqual(result["out_of_scope_changes"], [])

    def test_round_scoped_observer_takes_priority_over_stale_global_observer(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = seed_scope_files(root)
            write_text(
                paths["codex_tasks"] / "ROUND-CODEX" / "CODEX_ALLOWED_SCOPE.md",
                "- `scripts/execution_score.py`",
            )
            write_text(
                paths["codex_tasks"] / "ROUND-CODEX" / "CODEX_FORBIDDEN_SCOPE.md",
                "- `runtime/kernel/`",
            )
            write_json(paths["observer"], {"round_id": "ROUND-OTHER", "files_changed": ["scripts/stale.py"]})
            write_json(
                paths["codex_tasks"] / "ROUND-CODEX" / "codex_output" / "OBSERVER_FILE_CHANGES.json",
                {"round_id": "ROUND-CODEX", "changed_files": ["scripts/execution_score.py"]},
            )

            result = scan_codex_scope(
                round_id="ROUND-CODEX",
                observer_path=paths["observer"],
                codex_task_root=paths["codex_tasks"],
                output_dir=paths["verification"],
                results_root=paths["results"],
            )

            self.assertTrue(result["passed"])
            self.assertEqual(result["changed_files"], ["scripts/execution_score.py"])

    def test_task_changed_files_drive_scope_check_with_external_warning(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = seed_scope_files(root)
            write_text(
                paths["codex_tasks"] / "ROUND-CODEX" / "CODEX_ALLOWED_SCOPE.md",
                "- `sandbox_projects/demo/`",
            )
            write_json(
                paths["observer"],
                {
                    "round_id": "ROUND-CODEX",
                    "raw_changed_files": [
                        "sandbox_projects/demo/index.html",
                        "runtime/iteration_loop/UI_RUNNER_STATE.json",
                        "ui/workbench_control_room.py",
                    ],
                    "task_changed_files": ["sandbox_projects/demo/index.html"],
                    "workbench_runtime_files": ["runtime/iteration_loop/UI_RUNNER_STATE.json"],
                    "external_workspace_changes": ["ui/workbench_control_room.py"],
                    "changed_files": [
                        "sandbox_projects/demo/index.html",
                        "runtime/iteration_loop/UI_RUNNER_STATE.json",
                        "ui/workbench_control_room.py",
                    ],
                },
            )

            result = scan_codex_scope(
                round_id="ROUND-CODEX",
                observer_path=paths["observer"],
                codex_task_root=paths["codex_tasks"],
                output_dir=paths["verification"],
                results_root=paths["results"],
            )

            self.assertTrue(result["passed"])
            self.assertEqual(result["changed_files"], ["sandbox_projects/demo/index.html"])
            self.assertEqual(result["task_changed_files"], ["sandbox_projects/demo/index.html"])
            self.assertEqual(result["workbench_runtime_files"], ["runtime/iteration_loop/UI_RUNNER_STATE.json"])
            self.assertEqual(result["external_workspace_changes"], ["ui/workbench_control_room.py"])
            self.assertEqual(result["out_of_scope_changes"], [])
            self.assertEqual(result["forbidden_changes"], [])
            self.assertIn("External workspace changes detected", result["warnings"][0])

    def test_empty_task_changed_files_do_not_fallback_to_result_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = seed_scope_files(root)
            write_json(
                paths["observer"],
                {
                    "round_id": "ROUND-CODEX",
                    "raw_changed_files": ["ui/workbench_control_room.py"],
                    "task_changed_files": [],
                    "external_workspace_changes": ["ui/workbench_control_room.py"],
                },
            )
            write_json(
                paths["results"] / "ROUND-CODEX" / "RESULT.json",
                {"round_id": "ROUND-CODEX", "files_changed": ["runtime/test_creation/codex_test_marker.txt"]},
            )

            result = scan_codex_scope(
                round_id="ROUND-CODEX",
                observer_path=paths["observer"],
                codex_task_root=paths["codex_tasks"],
                output_dir=paths["verification"],
                results_root=paths["results"],
            )

            self.assertFalse(result["passed"])
            self.assertEqual(result["changed_files"], [])
            self.assertFalse(result["checks"]["changed_files_found"])

    def test_result_files_changed_is_fallback_when_observer_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = seed_scope_files(root)
            write_text(
                paths["codex_tasks"] / "ROUND-CODEX" / "CODEX_ALLOWED_SCOPE.md",
                "- `scripts/execution_score.py`",
            )
            write_json(
                paths["results"] / "ROUND-CODEX" / "RESULT.json",
                {"round_id": "ROUND-CODEX", "files_changed": ["scripts/execution_score.py"]},
            )

            result = scan_codex_scope(
                round_id="ROUND-CODEX",
                observer_path=paths["observer"],
                codex_task_root=paths["codex_tasks"],
                output_dir=paths["verification"],
                results_root=paths["results"],
            )

            self.assertTrue(result["checks"]["changed_files_found"])
            self.assertEqual(result["changed_files"], ["scripts/execution_score.py"])


if __name__ == "__main__":
    unittest.main()
