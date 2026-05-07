from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.codex_result_intake import intake_codex_result
from scripts.round_summary_generator import generate_round_summary
from scripts.round_queue_guard import evaluate_gate


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def write_complete_codex_output(root: Path, round_id: str = "ROUND-CODEX") -> Path:
    output = root / "codex_tasks" / round_id / "codex_output"
    write_json(
        output / "RESULT.json",
        {
            "round_id": round_id,
            "task_id": "TASK-CODEX",
            "status": "collected",
            "declared_completion": True,
            "files_changed": ["scripts/example.py"],
            "commands_run": [],
            "tests_run": ["python -m unittest"],
            "known_risks": [],
        },
    )
    write_text(output / "PATCH_SUMMARY.md", "# Patch Summary\n\nChanged scripts/example.py")
    write_text(output / "TEST_OUTPUT.md", "# Test Output\n\nOK")
    write_text(output / "CONCLUSION.md", "# Conclusion\n\nDone")
    write_text(output / "ROUND_SUMMARY.md", "# Round Summary\n\nCodex completed the round.")
    write_text(
        output / "TASK_RESULTS" / "TASK-CODEX_RESULT.md",
        """# Task Result

## 修改了什么

- Codex changed scripts/example.py.

## 修改文件

- scripts/example.py

## 验证命令

- python -m unittest

## 验证结果

- OK

## 风险/未完成

- No known risks.

## 下一步建议

- continue
""",
    )
    return output


class CodexResultIntakeTests(unittest.TestCase):
    def test_complete_codex_output_is_archived(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_complete_codex_output(root)

            result = intake_codex_result(
                "ROUND-CODEX",
                codex_task_root=root / "codex_tasks",
                results_root=root / "results",
            )

            archive = root / "results" / "ROUND-CODEX"
            self.assertEqual(result["status"], "collected")
            for filename in ["RESULT.json", "PATCH_SUMMARY.md", "TEST_OUTPUT.md", "CONCLUSION.md", "ROUND_SUMMARY.md", "CODEX_RESULT_INTAKE.json"]:
                self.assertTrue((archive / filename).exists(), filename)
            self.assertTrue((archive / "TASK_RESULTS" / "TASK-CODEX_RESULT.md").exists())
            archived_result = json.loads((archive / "RESULT.json").read_text(encoding="utf-8"))
            self.assertTrue(archived_result["declared_completion"])
            self.assertEqual(archived_result["intake_status"], "collected")

    def test_missing_task_id_is_inferred_from_task_result_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            output = write_complete_codex_output(root, round_id="ROUND-CODEX-NO-TASK-ID")
            source_result = json.loads((output / "RESULT.json").read_text(encoding="utf-8"))
            source_result.pop("task_id")
            write_json(output / "RESULT.json", source_result)

            intake_codex_result(
                "ROUND-CODEX-NO-TASK-ID",
                codex_task_root=root / "codex_tasks",
                results_root=root / "results",
            )

            archive = root / "results" / "ROUND-CODEX-NO-TASK-ID"
            archived_result = json.loads((archive / "RESULT.json").read_text(encoding="utf-8"))
            self.assertEqual(archived_result["task_id"], "TASK-CODEX")
            self.assertFalse((archive / "TASK_RESULTS" / "ROUND-CODEX-NO-TASK-ID_RESULT.md").exists())

    def test_reintake_removes_stale_round_id_fallback_when_task_id_is_inferred(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            output = write_complete_codex_output(root, round_id="ROUND-CODEX-REINTAKE")
            source_result = json.loads((output / "RESULT.json").read_text(encoding="utf-8"))
            source_result.pop("task_id")
            write_json(output / "RESULT.json", source_result)
            archive = root / "results" / "ROUND-CODEX-REINTAKE"
            write_text(archive / "TASK_RESULTS" / "ROUND-CODEX-REINTAKE_RESULT.md", "# Old generated fallback")

            intake_codex_result(
                "ROUND-CODEX-REINTAKE",
                codex_task_root=root / "codex_tasks",
                results_root=root / "results",
            )

            self.assertFalse((archive / "TASK_RESULTS" / "ROUND-CODEX-REINTAKE_RESULT.md").exists())
            self.assertTrue((archive / "TASK_RESULTS" / "TASK-CODEX_RESULT.md").exists())

    def test_generated_task_result_uses_verifier_required_headings(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            output = write_complete_codex_output(root)
            for path in (output / "TASK_RESULTS").glob("*.md"):
                path.unlink()

            intake_codex_result(
                "ROUND-CODEX",
                codex_task_root=root / "codex_tasks",
                results_root=root / "results",
            )

            content = (root / "results" / "ROUND-CODEX" / "TASK_RESULTS" / "ROUND-CODEX_RESULT.md").read_text(encoding="utf-8")
            for heading in [
                "## What Changed",
                "## Modified Files",
                "## Verification Command",
                "## Verification Result",
                "## Risks / Unfinished",
                "## Next Recommendation",
            ]:
                self.assertIn(heading, content)

    def test_missing_round_summary_blocks_intake(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            output = write_complete_codex_output(root)
            (output / "ROUND_SUMMARY.md").unlink()

            result = intake_codex_result(
                "ROUND-CODEX",
                codex_task_root=root / "codex_tasks",
                results_root=root / "results",
            )

            archived = json.loads((root / "results" / "ROUND-CODEX" / "RESULT.json").read_text(encoding="utf-8"))
            self.assertEqual(result["status"], "blocked")
            self.assertIn("ROUND_SUMMARY.md", result["missing_artifacts"])
            self.assertFalse(archived["declared_completion"])

    def test_missing_task_result_blocks_intake(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            output = write_complete_codex_output(root)
            for path in (output / "TASK_RESULTS").glob("*.md"):
                path.unlink()

            result = intake_codex_result(
                "ROUND-CODEX",
                codex_task_root=root / "codex_tasks",
                results_root=root / "results",
            )

            archived = json.loads((root / "results" / "ROUND-CODEX" / "RESULT.json").read_text(encoding="utf-8"))
            self.assertEqual(result["status"], "blocked")
            self.assertIn("TASK_RESULTS/*_RESULT.md", result["missing_artifacts"])
            self.assertFalse(archived["declared_completion"])

    def test_missing_result_json_blocks_intake(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            output = root / "codex_tasks" / "ROUND-CODEX" / "codex_output"
            write_text(output / "PATCH_SUMMARY.md", "# Patch")
            write_text(output / "TEST_OUTPUT.md", "# Tests")
            write_text(output / "CONCLUSION.md", "# Conclusion")
            write_text(output / "ROUND_SUMMARY.md", "# Summary")
            write_text(output / "TASK_RESULTS" / "TASK-CODEX_RESULT.md", "# Task Result")

            result = intake_codex_result(
                "ROUND-CODEX",
                codex_task_root=root / "codex_tasks",
                results_root=root / "results",
            )

            archived = json.loads((root / "results" / "ROUND-CODEX" / "RESULT.json").read_text(encoding="utf-8"))
            self.assertEqual(result["status"], "blocked")
            self.assertFalse(archived["declared_completion"])
            self.assertIn("RESULT.json", result["missing_artifacts"])
            self.assertEqual(archived["intake_status"], "blocked")

    def test_archived_codex_output_can_enter_summary_and_gate_flow(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_complete_codex_output(root)
            intake_codex_result(
                "ROUND-CODEX",
                codex_task_root=root / "codex_tasks",
                results_root=root / "results",
            )
            write_json(
                root / "verification" / "VERIFICATION_RESULT.json",
                {
                    "round_id": "ROUND-CODEX",
                    "verification_status": "passed",
                    "status": "passed",
                    "passed": True,
                    "summary_quality_passed": True,
                    "checks": {
                        "scope_clean": True,
                        "summary_quality_passed": True,
                    },
                },
            )
            write_json(root / "observer" / "LATEST_FILE_CHANGES.json", {"forbidden_changes": []})
            write_json(root / "iteration" / "CURRENT_ROUND.json", {"round_id": "ROUND-CODEX"})

            gate = evaluate_gate(
                round_id="ROUND-CODEX",
                iteration_dir=root / "iteration",
                results_root=root / "results",
                verification_dir=root / "verification",
                observer_dir=root / "observer",
            )
            summary = generate_round_summary(
                round_id="ROUND-CODEX",
                results_root=root / "results",
                verification_dir=root / "verification",
            )

            self.assertEqual(gate["gate_status"], "pass")
            self.assertEqual(gate["next_allowed_action"], "start_next_ready_round")
            self.assertEqual(summary["status"], "summary_generated")
            self.assertTrue((root / "results" / "ROUND-CODEX" / "ROUND_SUMMARY.md").exists())


if __name__ == "__main__":
    unittest.main()
