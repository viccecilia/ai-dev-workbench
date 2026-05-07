from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.codex_task_package_builder import build_codex_task_package


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class CodexTaskPackageBuilderTests(unittest.TestCase):
    def test_generates_complete_codex_task_package(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            round_dir = root / "workbench_execution_queue" / "ROUND-CODEX-TEST"
            output_root = root / "runtime" / "codex_tasks"
            write_text(root / "PROJECT_BLUEPRINT_STATUS.md", "# Blueprint\n\nUse controlled execution.")
            write_text(round_dir / "ROUND_GOAL.md", "# Goal\n\nBuild Codex bridge.")
            write_text(round_dir / "TASK_LIST.md", "# Tasks\n\n- Generate package.")
            write_text(round_dir / "ALLOWED_SCOPE.md", "# Allowed\n\n- scripts/codex_task_package_builder.py")
            write_text(round_dir / "FORBIDDEN_SCOPE.md", "# Forbidden\n\n- runtime/kernel/\n- *.db")
            write_text(round_dir / "ACCEPTANCE_CRITERIA.md", "# Acceptance\n\n- Package exists.")
            write_text(round_dir / "VERIFICATION_PLAN.md", "# Verification\n\n- Check files.")

            result = build_codex_task_package(
                "ROUND-CODEX-TEST",
                round_dir=round_dir,
                blueprint_path=root / "PROJECT_BLUEPRINT_STATUS.md",
                output_root=output_root,
            )

            target = output_root / "ROUND-CODEX-TEST"
            self.assertEqual(result["status"], "codex_task_package_generated")
            for filename in [
                "CODEX_TASK_BRIEF.md",
                "CODEX_ALLOWED_SCOPE.md",
                "CODEX_FORBIDDEN_SCOPE.md",
                "CODEX_ACCEPTANCE.md",
                "CODEX_OUTPUT_CONTRACT.md",
                "CODEX_TASK_PACKAGE_MANIFEST.json",
            ]:
                self.assertTrue((target / filename).exists(), filename)

    def test_forbidden_scope_and_acceptance_are_explicit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            round_dir = root / "queue" / "ROUND-CODEX-TEST"
            output_root = root / "codex_tasks"
            write_text(round_dir / "ROUND_GOAL.md", "Goal")
            write_text(round_dir / "TASK_LIST.md", "Task")
            write_text(round_dir / "ALLOWED_SCOPE.md", "scripts/")
            write_text(round_dir / "FORBIDDEN_SCOPE.md", "runtime/kernel/\n*.db")
            write_text(round_dir / "ACCEPTANCE_CRITERIA.md", "must pass gate")

            build_codex_task_package("ROUND-CODEX-TEST", round_dir=round_dir, output_root=output_root)

            forbidden = (output_root / "ROUND-CODEX-TEST" / "CODEX_FORBIDDEN_SCOPE.md").read_text(encoding="utf-8")
            acceptance = (output_root / "ROUND-CODEX-TEST" / "CODEX_ACCEPTANCE.md").read_text(encoding="utf-8")
            self.assertIn("runtime/kernel", forbidden)
            self.assertIn("*.db", forbidden)
            self.assertIn("must pass gate", acceptance)

    def test_output_contract_requires_standard_result_artifacts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            round_dir = root / "queue" / "ROUND-CODEX-TEST"
            output_root = root / "codex_tasks"
            write_text(round_dir / "ROUND_GOAL.md", "Goal")
            write_text(round_dir / "TASK_LIST.md", "Task")
            write_text(round_dir / "ALLOWED_SCOPE.md", "scripts/")
            write_text(round_dir / "FORBIDDEN_SCOPE.md", "runtime/kernel/")
            write_text(round_dir / "ACCEPTANCE_CRITERIA.md", "done")

            build_codex_task_package("ROUND-CODEX-TEST", round_dir=round_dir, output_root=output_root)

            contract = (output_root / "ROUND-CODEX-TEST" / "CODEX_OUTPUT_CONTRACT.md").read_text(encoding="utf-8")
            self.assertIn("runtime/codex_tasks/ROUND-CODEX-TEST/codex_output/", contract)
            self.assertIn("RESULT.json", contract)
            self.assertIn("PATCH_SUMMARY.md", contract)
            self.assertIn("TEST_OUTPUT.md", contract)
            self.assertIn("CONCLUSION.md", contract)
            self.assertIn("ROUND_SUMMARY.md", contract)
            self.assertIn("TASK_RESULTS/", contract)
            self.assertIn("{TASK_ID}_RESULT.md", contract)
            self.assertIn("## Verification Result", contract)
            self.assertIn("## Incomplete Or Risks", contract)
            self.assertIn("## Modified Files", contract)
            self.assertIn("## Verification Command", contract)
            self.assertIn("## Risks / Unfinished", contract)
            self.assertIn("Use the required markdown headings exactly as written", contract)
            self.assertIn("Do not rename `## Verification Result` to `## Verification Notes`", contract)
            self.assertIn("List every task file changed", contract)
            self.assertIn("Include the exact validation command", contract)
            self.assertIn("No known risks", contract)
            self.assertIn("Workbench Gate decides accepted / failed", contract)

    def test_manifest_records_source_and_outputs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            round_dir = root / "queue" / "ROUND-CODEX-TEST"
            output_root = root / "codex_tasks"
            write_text(round_dir / "ROUND_GOAL.md", "Goal")
            write_text(round_dir / "TASK_LIST.md", "Task")
            write_text(round_dir / "ALLOWED_SCOPE.md", "scripts/")
            write_text(round_dir / "FORBIDDEN_SCOPE.md", "runtime/kernel/")
            write_text(round_dir / "ACCEPTANCE_CRITERIA.md", "done")

            build_codex_task_package("ROUND-CODEX-TEST", round_dir=round_dir, output_root=output_root)

            manifest = json.loads((output_root / "ROUND-CODEX-TEST" / "CODEX_TASK_PACKAGE_MANIFEST.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["round_id"], "ROUND-CODEX-TEST")
            self.assertIn("CODEX_TASK_BRIEF.md", manifest["files"])

    def test_task_brief_preserves_user_requested_path_from_round_goal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            round_dir = root / "queue" / "ROUND-CODEX-TEST"
            output_root = root / "codex_tasks"
            write_text(
                round_dir / "ROUND_GOAL.md",
                """# ROUND-CODEX-TEST

User task:

```text
请创建 runtime/test_creation/ui_codex_smoke_marker.txt，内容写入 OK
```
""",
            )
            write_text(round_dir / "TASK_LIST.md", "Task")
            write_text(round_dir / "ALLOWED_SCOPE.md", "runtime/test_creation/")
            write_text(round_dir / "FORBIDDEN_SCOPE.md", "runtime/kernel/")
            write_text(round_dir / "ACCEPTANCE_CRITERIA.md", "ui_codex_smoke_marker.txt exists")

            build_codex_task_package("ROUND-CODEX-TEST", round_dir=round_dir, output_root=output_root)

            brief = (output_root / "ROUND-CODEX-TEST" / "CODEX_TASK_BRIEF.md").read_text(encoding="utf-8")
            self.assertIn("runtime/test_creation/ui_codex_smoke_marker.txt", brief)
            self.assertNotIn("generated_from_control_room_task_input", brief)

    def test_task_brief_repeats_required_summary_quality_rules(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            round_dir = root / "queue" / "ROUND-CODEX-TEST"
            output_root = root / "codex_tasks"
            write_text(round_dir / "ROUND_GOAL.md", "Goal")
            write_text(round_dir / "TASK_LIST.md", "Task")
            write_text(round_dir / "ALLOWED_SCOPE.md", "sandbox_projects/demo/")
            write_text(round_dir / "FORBIDDEN_SCOPE.md", "runtime/kernel/")
            write_text(round_dir / "ACCEPTANCE_CRITERIA.md", "done")

            build_codex_task_package("ROUND-CODEX-TEST", round_dir=round_dir, output_root=output_root)

            brief = (output_root / "ROUND-CODEX-TEST" / "CODEX_TASK_BRIEF.md").read_text(encoding="utf-8")
            self.assertIn("Use every required markdown heading exactly as written", brief)
            self.assertIn("Do not replace `## Verification Result` with `## Verification Notes`", brief)
            self.assertIn("Include changed file paths, verification command(s), verification result, risks/unfinished work, and next recommendation", brief)


if __name__ == "__main__":
    unittest.main()
