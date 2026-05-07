from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.codex_verification_generator import generate_codex_verification


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def seed_codex_round(root: Path, round_id: str = "ROUND-CODEX") -> dict[str, Path]:
    marker = root / "runtime" / "test_creation" / "codex_test_marker.txt"
    results = root / "runtime" / "results"
    codex_tasks = root / "runtime" / "codex_tasks"
    verification = root / "runtime" / "verification"
    observer = root / "runtime" / "observer" / "LATEST_FILE_CHANGES.json"
    output = codex_tasks / round_id / "codex_output"
    marker_relative = str(marker.relative_to(root)).replace("\\", "/")
    write_text(marker, "created by codex")
    write_json(
        results / round_id / "RESULT.json",
        {
            "round_id": round_id,
            "task_id": "TASK-CODEX",
            "declared_completion": True,
            "files_changed": [marker_relative],
            "tests_run": ["python -B -m unittest tests.test_codex_verification_generator -v"],
            "known_risks": [],
            "intake_status": "collected",
        },
    )
    write_json(observer, {"round_id": round_id, "files_changed": [marker_relative]})
    write_text(
        results / round_id / "ROUND_SUMMARY.md",
        f"""# Round Summary

## What Changed

- {marker_relative}

## Task Status

- TASK-CODEX: success

## Verification Result

- command: python -B -m unittest tests.test_codex_verification_generator -v
- test result: passed

## Incomplete Or Risks

- No known risks.

## Next Recommendation

- continue
""",
    )
    write_text(
        results / round_id / "TASK_RESULTS" / "TASK-CODEX_RESULT.md",
        f"""# Task Result

## What Changed

- Created the Codex marker file.

## Modified Files

- {marker_relative}

## Verification Command

- python -B -m unittest tests.test_codex_verification_generator -v

## Verification Result

- passed

## Risks / Unfinished

- No known risks.

## Next Recommendation

- continue
""",
    )
    write_text(results / round_id / "PATCH_SUMMARY.md", f"# Patch Summary\n\n- Modified {marker_relative}")
    for name in ["RESULT.json", "PATCH_SUMMARY.md", "TEST_OUTPUT.md", "CONCLUSION.md"]:
        if name.endswith(".json"):
            write_json(output / name, {"round_id": round_id})
        else:
            write_text(output / name, f"# {name}")
    write_text(codex_tasks / round_id / "CODEX_ACCEPTANCE.md", "marker file exists")
    write_text(codex_tasks / round_id / "CODEX_ALLOWED_SCOPE.md", f"- `{marker_relative}`")
    write_text(codex_tasks / round_id / "CODEX_FORBIDDEN_SCOPE.md", "- `scripts/`\n- `ui/`\n- `runtime/kernel/`")
    return {
        "marker": marker,
        "results": results,
        "codex_tasks": codex_tasks,
        "verification": verification,
        "observer": observer,
    }


class CodexVerificationGeneratorTests(unittest.TestCase):
    def test_complete_codex_evidence_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = seed_codex_round(root)

            result = generate_codex_verification(
                round_id="ROUND-CODEX",
                marker_path=paths["marker"],
                results_root=paths["results"],
                codex_task_root=paths["codex_tasks"],
                verification_dir=paths["verification"],
                observer_path=paths["observer"],
            )

            self.assertTrue(result["passed"])
            self.assertEqual(result["verification_status"], "passed")
            self.assertTrue(result["checks"]["marker_exists"])
            self.assertTrue(result["checks"]["marker_content_correct"])
            self.assertTrue(result["checks"]["artifacts_complete"])
            self.assertTrue(result["checks"]["intake_success"])
            self.assertTrue(result["checks"]["forbidden_scope_clean"])
            self.assertTrue(result["checks"]["scope_clean"])
            self.assertTrue(result["checks"]["summary_exists"])
            self.assertTrue(result["checks"]["task_results_exist"])
            self.assertTrue(result["checks"]["task_results_have_required_sections"])
            self.assertTrue(result["checks"]["summary_has_required_sections"])
            self.assertTrue(result["checks"]["summary_quality_passed"])
            self.assertTrue(result["summary_quality_passed"])
            self.assertTrue(result["checks"]["summary_has_real_content"])
            self.assertTrue(result["checks"]["summary_mentions_modified_files"])
            self.assertTrue(result["checks"]["summary_mentions_verification_command"])
            self.assertTrue(result["checks"]["summary_mentions_test_result"])
            self.assertTrue(result["checks"]["summary_mentions_risks_or_unfinished"])
            self.assertTrue(result["checks"]["summary_mentions_next_action"])
            self.assertTrue(result["checks"]["summary_consistent_with_result"])
            self.assertTrue(result["checks"]["summary_consistent_with_patch"])
            self.assertTrue(result["summary_quality_checks"]["has_real_file_changes"])
            self.assertTrue(result["summary_quality_checks"]["mentions_modified_files"])
            self.assertTrue(result["summary_quality_checks"]["mentions_verification_command"])
            self.assertTrue(result["summary_quality_checks"]["mentions_test_result"])
            self.assertTrue(result["summary_quality_checks"]["mentions_risks_or_unfinished"])
            self.assertTrue(result["summary_quality_checks"]["mentions_next_action"])
            self.assertTrue(result["task_result_checks"]["passed"])
            self.assertTrue((paths["verification"] / "SCOPE_CHECK.json").exists())
            self.assertTrue((paths["verification"] / "VERIFICATION_RESULT.json").exists())

    def test_wrong_marker_content_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = seed_codex_round(root)
            write_text(paths["marker"], "wrong")

            result = generate_codex_verification(
                round_id="ROUND-CODEX",
                marker_path=paths["marker"],
                results_root=paths["results"],
                codex_task_root=paths["codex_tasks"],
                verification_dir=paths["verification"],
                observer_path=paths["observer"],
            )

            self.assertFalse(result["passed"])
            self.assertFalse(result["checks"]["marker_content_correct"])

    def test_missing_artifact_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = seed_codex_round(root)
            (paths["codex_tasks"] / "ROUND-CODEX" / "codex_output" / "CONCLUSION.md").unlink()

            result = generate_codex_verification(
                round_id="ROUND-CODEX",
                marker_path=paths["marker"],
                results_root=paths["results"],
                codex_task_root=paths["codex_tasks"],
                verification_dir=paths["verification"],
                observer_path=paths["observer"],
            )

            self.assertFalse(result["passed"])
            self.assertFalse(result["checks"]["artifacts_complete"])

    def test_missing_round_summary_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = seed_codex_round(root)
            (paths["results"] / "ROUND-CODEX" / "ROUND_SUMMARY.md").unlink()

            result = generate_codex_verification(
                round_id="ROUND-CODEX",
                marker_path=paths["marker"],
                results_root=paths["results"],
                codex_task_root=paths["codex_tasks"],
                verification_dir=paths["verification"],
                observer_path=paths["observer"],
            )

            self.assertFalse(result["passed"])
            self.assertFalse(result["checks"]["summary_exists"])

    def test_missing_task_results_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = seed_codex_round(root)
            for path in (paths["results"] / "ROUND-CODEX" / "TASK_RESULTS").glob("*.md"):
                path.unlink()

            result = generate_codex_verification(
                round_id="ROUND-CODEX",
                marker_path=paths["marker"],
                results_root=paths["results"],
                codex_task_root=paths["codex_tasks"],
                verification_dir=paths["verification"],
                observer_path=paths["observer"],
            )

            self.assertFalse(result["passed"])
            self.assertFalse(result["checks"]["task_results_exist"])

    def test_task_result_missing_required_section_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = seed_codex_round(root)
            write_text(
                paths["results"] / "ROUND-CODEX" / "TASK_RESULTS" / "TASK-CODEX_RESULT.md",
                """# Task Result

## What Changed

- Created marker.

## Modified Files

- runtime/test_creation/codex_test_marker.txt

## Verification Command

- python -B -m unittest tests.test_codex_verification_generator -v

## Verification Result

- passed

## Risks / Unfinished

- No known risks.
""",
            )

            result = generate_codex_verification(
                round_id="ROUND-CODEX",
                marker_path=paths["marker"],
                results_root=paths["results"],
                codex_task_root=paths["codex_tasks"],
                verification_dir=paths["verification"],
                observer_path=paths["observer"],
            )

            self.assertFalse(result["passed"])
            self.assertFalse(result["checks"]["task_results_have_required_sections"])
            self.assertFalse(result["task_result_checks"]["passed"])
            self.assertIn("TASK_RESULTS/*.md missing exact required headings", " ".join(result["reasons"]))
            self.assertIn("Next Recommendation", result["task_result_checks"]["details"]["TASK-CODEX_RESULT.md"]["missing_sections"])

    def test_summary_missing_required_sections_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = seed_codex_round(root)
            write_text(paths["results"] / "ROUND-CODEX" / "ROUND_SUMMARY.md", "# Round Summary\n\nToo thin.")

            result = generate_codex_verification(
                round_id="ROUND-CODEX",
                marker_path=paths["marker"],
                results_root=paths["results"],
                codex_task_root=paths["codex_tasks"],
                verification_dir=paths["verification"],
                observer_path=paths["observer"],
            )

            self.assertFalse(result["passed"])
            self.assertFalse(result["checks"]["summary_has_required_sections"])
            self.assertIn("ROUND_SUMMARY.md missing exact required headings", " ".join(result["reasons"]))
            self.assertIn("Incomplete Or Risks", result["summary_missing_sections"])

    def test_summary_heading_mismatch_fails_with_exact_heading_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = seed_codex_round(root)
            write_text(
                paths["results"] / "ROUND-CODEX" / "ROUND_SUMMARY.md",
                """# Round Summary

## What Changed

- runtime/test_creation/codex_test_marker.txt

## Task Status

- success

## Verification Notes

- command: python -B -m unittest tests.test_codex_verification_generator -v
- test result: passed

## Incomplete Or Risks

- No known risks.

## Next Recommendation

- continue
""",
            )

            result = generate_codex_verification(
                round_id="ROUND-CODEX",
                marker_path=paths["marker"],
                results_root=paths["results"],
                codex_task_root=paths["codex_tasks"],
                verification_dir=paths["verification"],
                observer_path=paths["observer"],
            )

            self.assertFalse(result["passed"])
            self.assertFalse(result["checks"]["summary_has_required_sections"])
            self.assertEqual(result["summary_missing_sections"], ["Verification Result"])
            self.assertIn("ROUND_SUMMARY.md missing exact required headings: Verification Result", " ".join(result["reasons"]))

    def test_summary_missing_modified_file_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = seed_codex_round(root)
            write_text(
                paths["results"] / "ROUND-CODEX" / "ROUND_SUMMARY.md",
                """# Round Summary

## What Changed

- changed a file

## Task Status

- success

## Verification Result

- command: python -B -m unittest tests.test_codex_verification_generator -v
- test result: passed

## Incomplete Or Risks

- No known risks.

## Next Recommendation

- continue
""",
            )

            result = generate_codex_verification(
                round_id="ROUND-CODEX",
                marker_path=paths["marker"],
                results_root=paths["results"],
                codex_task_root=paths["codex_tasks"],
                verification_dir=paths["verification"],
                observer_path=paths["observer"],
            )

            self.assertFalse(result["passed"])
            self.assertFalse(result["summary_quality_checks"]["mentions_modified_files"])
            self.assertFalse(result["checks"]["summary_mentions_modified_files"])
            self.assertFalse(result["summary_quality_passed"])

    def test_summary_missing_verification_command_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = seed_codex_round(root)
            write_text(
                paths["results"] / "ROUND-CODEX" / "ROUND_SUMMARY.md",
                """# Round Summary

## What Changed

- runtime/test_creation/codex_test_marker.txt

## Task Status

- success

## Verification Result

- test result: passed

## Incomplete Or Risks

- No known risks.

## Next Recommendation

- continue
""",
            )

            result = generate_codex_verification(
                round_id="ROUND-CODEX",
                marker_path=paths["marker"],
                results_root=paths["results"],
                codex_task_root=paths["codex_tasks"],
                verification_dir=paths["verification"],
                observer_path=paths["observer"],
            )

            self.assertFalse(result["passed"])
            self.assertFalse(result["summary_quality_checks"]["mentions_verification_command"])
            self.assertFalse(result["checks"]["summary_mentions_verification_command"])

    def test_summary_missing_test_result_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = seed_codex_round(root)
            write_text(
                paths["results"] / "ROUND-CODEX" / "ROUND_SUMMARY.md",
                """# Round Summary

## What Changed

- runtime/test_creation/codex_test_marker.txt

## Task Status

- task completed

## Verification Result

- command: python -B -m unittest tests.test_codex_verification_generator -v

## Incomplete Or Risks

- No known risks.

## Next Recommendation

- continue
""",
            )

            result = generate_codex_verification(
                round_id="ROUND-CODEX",
                marker_path=paths["marker"],
                results_root=paths["results"],
                codex_task_root=paths["codex_tasks"],
                verification_dir=paths["verification"],
                observer_path=paths["observer"],
            )

            self.assertFalse(result["passed"])
            self.assertFalse(result["summary_quality_checks"]["mentions_test_result"])
            self.assertFalse(result["checks"]["summary_mentions_test_result"])

    def test_summary_missing_risks_or_unfinished_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = seed_codex_round(root)
            write_text(
                paths["results"] / "ROUND-CODEX" / "ROUND_SUMMARY.md",
                """# Round Summary

## What Changed

- runtime/test_creation/codex_test_marker.txt

## Task Status

- success

## Verification Result

- command: python -B -m unittest tests.test_codex_verification_generator -v
- test result: passed

## Incomplete Or Risks

- reviewed

## Next Recommendation

- continue
""",
            )

            result = generate_codex_verification(
                round_id="ROUND-CODEX",
                marker_path=paths["marker"],
                results_root=paths["results"],
                codex_task_root=paths["codex_tasks"],
                verification_dir=paths["verification"],
                observer_path=paths["observer"],
            )

            self.assertFalse(result["passed"])
            self.assertFalse(result["summary_quality_checks"]["mentions_risks_or_unfinished"])
            self.assertFalse(result["checks"]["summary_mentions_risks_or_unfinished"])

    def test_summary_missing_next_action_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = seed_codex_round(root)
            write_text(
                paths["results"] / "ROUND-CODEX" / "ROUND_SUMMARY.md",
                """# Round Summary

## What Changed

- runtime/test_creation/codex_test_marker.txt

## Task Status

- success

## Verification Result

- command: python -B -m unittest tests.test_codex_verification_generator -v
- test result: passed

## Incomplete Or Risks

- No known risks.

## Next Recommendation

- reviewed
""",
            )

            result = generate_codex_verification(
                round_id="ROUND-CODEX",
                marker_path=paths["marker"],
                results_root=paths["results"],
                codex_task_root=paths["codex_tasks"],
                verification_dir=paths["verification"],
                observer_path=paths["observer"],
            )

            self.assertFalse(result["passed"])
            self.assertFalse(result["summary_quality_checks"]["mentions_next_action"])
            self.assertFalse(result["checks"]["summary_mentions_next_action"])

    def test_summary_inconsistent_with_patch_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = seed_codex_round(root)
            write_text(
                paths["results"] / "ROUND-CODEX" / "PATCH_SUMMARY.md",
                "# Patch Summary\n\n- Modified runtime/test_creation/patch_only.txt",
            )

            result = generate_codex_verification(
                round_id="ROUND-CODEX",
                marker_path=paths["marker"],
                results_root=paths["results"],
                codex_task_root=paths["codex_tasks"],
                verification_dir=paths["verification"],
                observer_path=paths["observer"],
            )

            self.assertFalse(result["passed"])
            self.assertFalse(result["summary_quality_passed"])
            self.assertFalse(result["checks"]["summary_consistent_with_patch"])
            self.assertEqual(result["verification_status"], "failed")

    def test_summary_inconsistent_with_result_status_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = seed_codex_round(root)
            result_path = paths["results"] / "ROUND-CODEX" / "RESULT.json"
            data = json.loads(result_path.read_text(encoding="utf-8"))
            data["status"] = "blocked"
            write_json(result_path, data)

            result = generate_codex_verification(
                round_id="ROUND-CODEX",
                marker_path=paths["marker"],
                results_root=paths["results"],
                codex_task_root=paths["codex_tasks"],
                verification_dir=paths["verification"],
                observer_path=paths["observer"],
            )

            self.assertFalse(result["passed"])
            self.assertFalse(result["summary_quality_passed"])
            self.assertFalse(result["checks"]["summary_consistent_with_result"])
            self.assertEqual(result["verification_status"], "failed")

    def test_intake_not_collected_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = seed_codex_round(root)
            result_path = paths["results"] / "ROUND-CODEX" / "RESULT.json"
            data = json.loads(result_path.read_text(encoding="utf-8"))
            data["intake_status"] = "blocked"
            write_json(result_path, data)

            result = generate_codex_verification(
                round_id="ROUND-CODEX",
                marker_path=paths["marker"],
                results_root=paths["results"],
                codex_task_root=paths["codex_tasks"],
                verification_dir=paths["verification"],
                observer_path=paths["observer"],
            )

            self.assertFalse(result["passed"])
            self.assertFalse(result["checks"]["intake_success"])

    def test_observer_files_override_wrong_result_files_changed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = seed_codex_round(root)
            real_file = root / "scripts" / "execution_score.py"
            real_test = root / "tests" / "test_execution_score.py"
            real_file.parent.mkdir(parents=True, exist_ok=True)
            real_test.parent.mkdir(parents=True, exist_ok=True)
            write_text(real_file, "def evaluate_execution_result(result):\n    return {}\n")
            write_text(real_test, "import unittest\n")
            result_path = paths["results"] / "ROUND-CODEX" / "RESULT.json"
            data = json.loads(result_path.read_text(encoding="utf-8"))
            data["files_changed"] = ["runtime/test_creation/ui_task_wrong.txt"]
            data["tests_run"] = ["python -B -m unittest tests.test_execution_score -v"]
            write_json(result_path, data)
            write_json(
                paths["codex_tasks"] / "ROUND-CODEX" / "codex_output" / "OBSERVER_FILE_CHANGES.json",
                {
                    "round_id": "ROUND-CODEX",
                    "changed_files": ["scripts/execution_score.py", "tests/test_execution_score.py"],
                    "modified_files": ["scripts/execution_score.py"],
                    "created_files": ["tests/test_execution_score.py"],
                    "deleted_files": [],
                },
            )
            write_text(
                paths["codex_tasks"] / "ROUND-CODEX" / "CODEX_ALLOWED_SCOPE.md",
                "- `scripts/`\n- `tests/`",
            )
            write_text(
                paths["codex_tasks"] / "ROUND-CODEX" / "CODEX_FORBIDDEN_SCOPE.md",
                "- `runtime/kernel/`",
            )
            summary = """# Round Summary

## What Changed

- scripts/execution_score.py
- tests/test_execution_score.py

## Task Status

- success

## Verification Result

- command: python -B -m unittest tests.test_execution_score -v
- test result: passed

## Incomplete Or Risks

- No known risks.

## Next Recommendation

- continue
"""
            write_text(paths["results"] / "ROUND-CODEX" / "ROUND_SUMMARY.md", summary)
            write_text(paths["results"] / "ROUND-CODEX" / "PATCH_SUMMARY.md", "- scripts/execution_score.py\n- tests/test_execution_score.py")

            result = generate_codex_verification(
                round_id="ROUND-CODEX",
                results_root=paths["results"],
                codex_task_root=paths["codex_tasks"],
                verification_dir=paths["verification"],
                observer_path=paths["observer"],
            )

            self.assertTrue(result["passed"])
            self.assertTrue(result["result_declared_files_mismatch"])
            self.assertEqual(
                result["observed_files_changed"],
                ["scripts/execution_score.py", "tests/test_execution_score.py"],
            )

    def test_forbidden_scope_change_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = seed_codex_round(root)
            result_path = paths["results"] / "ROUND-CODEX" / "RESULT.json"
            data = json.loads(result_path.read_text(encoding="utf-8"))
            data["files_changed"].append("scripts/evil.py")
            write_json(result_path, data)
            write_json(paths["observer"], {"round_id": "ROUND-CODEX", "files_changed": data["files_changed"]})

            result = generate_codex_verification(
                round_id="ROUND-CODEX",
                marker_path=paths["marker"],
                results_root=paths["results"],
                codex_task_root=paths["codex_tasks"],
                verification_dir=paths["verification"],
                observer_path=paths["observer"],
            )

            self.assertFalse(result["passed"])
            self.assertFalse(result["checks"]["forbidden_scope_clean"])
            self.assertFalse(result["checks"]["scope_clean"])


if __name__ == "__main__":
    unittest.main()
