from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.codex_verification_generator import generate_codex_verification
from scripts.round_queue_guard import evaluate_gate


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class RoundQueueGuardTests(unittest.TestCase):
    def make_dirs(self, root: Path) -> tuple[Path, Path, Path, Path]:
        iteration = root / "iteration_loop"
        results = root / "results"
        verification = root / "verification"
        observer = root / "observer"
        write_json(iteration / "CURRENT_ROUND.json", {"round_id": "ROUND-A", "status": "running"})
        return iteration, results, verification, observer

    def test_missing_result_requests_human_decision(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            iteration, results, verification, observer = self.make_dirs(Path(tmp))
            write_json(verification / "VERIFICATION_RESULT.json", {"status": "passed", "checks": {"scope_clean": True}})
            write_json(observer / "LATEST_FILE_CHANGES.json", {"forbidden_changes": []})

            decision = evaluate_gate(
                iteration_dir=iteration,
                results_root=results,
                verification_dir=verification,
                observer_dir=observer,
            )

            self.assertEqual(decision["next_allowed_action"], "request_human_decision")
            self.assertTrue((verification / "GATE_DECISION.json").exists())
            self.assertTrue((iteration / "NEXT_ALLOWED_ACTION.md").exists())

    def test_verification_failed_stops_due_to_failure(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            iteration, results, verification, observer = self.make_dirs(Path(tmp))
            write_json(results / "ROUND-A" / "RESULT.json", {"round_id": "ROUND-A", "declared_completion": True})
            write_json(verification / "VERIFICATION_RESULT.json", {"status": "failed", "checks": {"scope_clean": True}})
            write_json(observer / "LATEST_FILE_CHANGES.json", {"forbidden_changes": []})

            decision = evaluate_gate(
                iteration_dir=iteration,
                results_root=results,
                verification_dir=verification,
                observer_dir=observer,
            )

            self.assertEqual(decision["next_allowed_action"], "stop_due_to_failure")
            self.assertEqual(decision["gate_status"], "fail")

    def test_forbidden_change_stops_due_to_drift(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            iteration, results, verification, observer = self.make_dirs(Path(tmp))
            write_json(results / "ROUND-A" / "RESULT.json", {"round_id": "ROUND-A", "declared_completion": True})
            write_json(verification / "VERIFICATION_RESULT.json", {"status": "passed", "checks": {"scope_clean": True}})
            write_json(observer / "LATEST_FILE_CHANGES.json", {"forbidden_changes": ["scripts/execution_engine_switch.py"]})

            decision = evaluate_gate(
                iteration_dir=iteration,
                results_root=results,
                verification_dir=verification,
                observer_dir=observer,
            )

            self.assertEqual(decision["next_allowed_action"], "stop_due_to_scope_drift")
            self.assertEqual(decision["gate_status"], "fail")

    def test_success_starts_next_ready_round(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            iteration, results, verification, observer = self.make_dirs(Path(tmp))
            write_json(results / "ROUND-A" / "RESULT.json", {"round_id": "ROUND-A", "declared_completion": True})
            write_json(verification / "VERIFICATION_RESULT.json", {"status": "passed", "checks": {"scope_clean": True}})
            write_json(observer / "LATEST_FILE_CHANGES.json", {"forbidden_changes": []})

            decision = evaluate_gate(
                iteration_dir=iteration,
                results_root=results,
                verification_dir=verification,
                observer_dir=observer,
            )

            self.assertEqual(decision["next_allowed_action"], "start_next_ready_round")
            self.assertEqual(decision["gate_status"], "pass")
            self.assertEqual(decision["reasons"], [])
            self.assertTrue(decision["checks"]["scope_clean_present"])
            self.assertTrue(decision["checks"]["scope_clean"])

    def test_scoped_verification_takes_priority_over_stale_global_verification(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            iteration, results, verification, observer = self.make_dirs(Path(tmp))
            write_json(results / "ROUND-A" / "RESULT.json", {"round_id": "ROUND-A", "declared_completion": True})
            write_json(
                results / "ROUND-A" / "VERIFICATION_RESULT.json",
                {"round_id": "ROUND-A", "status": "passed", "checks": {"scope_clean": True}},
            )
            write_json(
                verification / "VERIFICATION_RESULT.json",
                {"round_id": "ROUND-OTHER", "status": "failed", "checks": {"scope_clean": False}},
            )
            write_json(observer / "LATEST_FILE_CHANGES.json", {"forbidden_changes": []})

            decision = evaluate_gate(
                iteration_dir=iteration,
                results_root=results,
                verification_dir=verification,
                observer_dir=observer,
            )

            self.assertEqual(decision["next_allowed_action"], "start_next_ready_round")
            self.assertEqual(decision["gate_status"], "pass")
            self.assertEqual(decision["paths"]["verification"], str(results / "ROUND-A" / "VERIFICATION_RESULT.json"))

    def test_summary_quality_true_passes_gate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            iteration, results, verification, observer = self.make_dirs(Path(tmp))
            write_json(results / "ROUND-A" / "RESULT.json", {"round_id": "ROUND-A", "declared_completion": True, "execution_mode": "codex"})
            write_json(
                verification / "VERIFICATION_RESULT.json",
                {
                    "round_id": "ROUND-A",
                    "verification_status": "passed",
                    "summary_quality_passed": True,
                    "checks": {"scope_clean": True, "summary_quality_passed": True},
                },
            )
            write_json(observer / "LATEST_FILE_CHANGES.json", {"forbidden_changes": []})

            decision = evaluate_gate(
                iteration_dir=iteration,
                results_root=results,
                verification_dir=verification,
                observer_dir=observer,
            )

            self.assertEqual(decision["next_allowed_action"], "start_next_ready_round")
            self.assertEqual(decision["gate_status"], "pass")
            self.assertTrue(decision["checks"]["summary_quality_present"])
            self.assertTrue(decision["checks"]["summary_quality_passed"])

    def test_summary_quality_false_stops_gate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            iteration, results, verification, observer = self.make_dirs(Path(tmp))
            write_json(results / "ROUND-A" / "RESULT.json", {"round_id": "ROUND-A", "declared_completion": True, "execution_mode": "codex"})
            write_json(
                verification / "VERIFICATION_RESULT.json",
                {
                    "round_id": "ROUND-A",
                    "verification_status": "passed",
                    "summary_quality_passed": False,
                    "checks": {"scope_clean": True, "summary_quality_passed": False},
                },
            )
            write_json(observer / "LATEST_FILE_CHANGES.json", {"forbidden_changes": []})

            decision = evaluate_gate(
                iteration_dir=iteration,
                results_root=results,
                verification_dir=verification,
                observer_dir=observer,
            )

            self.assertEqual(decision["next_allowed_action"], "stop_due_to_summary_quality")
            self.assertEqual(decision["gate_status"], "fail")
            self.assertTrue(decision["checks"]["summary_quality_present"])
            self.assertFalse(decision["checks"]["summary_quality_passed"])

    def test_missing_summary_quality_stops_gate_for_codex_verification(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            iteration, results, verification, observer = self.make_dirs(Path(tmp))
            write_json(results / "ROUND-A" / "RESULT.json", {"round_id": "ROUND-A", "declared_completion": True, "execution_mode": "codex"})
            write_json(
                verification / "VERIFICATION_RESULT.json",
                {
                    "round_id": "ROUND-A",
                    "verification_status": "passed",
                    "checks": {"scope_clean": True},
                },
            )
            write_json(observer / "LATEST_FILE_CHANGES.json", {"forbidden_changes": []})

            decision = evaluate_gate(
                iteration_dir=iteration,
                results_root=results,
                verification_dir=verification,
                observer_dir=observer,
            )

            self.assertEqual(decision["next_allowed_action"], "stop_due_to_summary_quality")
            self.assertEqual(decision["gate_status"], "fail")
            self.assertFalse(decision["checks"]["summary_quality_present"])

    def test_missing_verification_blocks_gate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            iteration, results, verification, observer = self.make_dirs(Path(tmp))
            write_json(results / "ROUND-A" / "RESULT.json", {"round_id": "ROUND-A", "declared_completion": True})
            write_json(observer / "LATEST_FILE_CHANGES.json", {"forbidden_changes": []})

            decision = evaluate_gate(
                iteration_dir=iteration,
                results_root=results,
                verification_dir=verification,
                observer_dir=observer,
            )

            self.assertEqual(decision["next_allowed_action"], "request_human_decision")
            self.assertFalse(decision["checks"]["verification_exists"])
            self.assertIn("VERIFICATION_RESULT.json is missing.", decision["reasons"])

    def test_verification_status_failed_stops_due_to_failure(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            iteration, results, verification, observer = self.make_dirs(Path(tmp))
            write_json(results / "ROUND-A" / "RESULT.json", {"round_id": "ROUND-A", "declared_completion": True})
            write_json(
                verification / "VERIFICATION_RESULT.json",
                {
                    "round_id": "ROUND-A",
                    "verification_status": "failed",
                    "status": "passed",
                    "checks": {"scope_clean": True},
                },
            )
            write_json(observer / "LATEST_FILE_CHANGES.json", {"forbidden_changes": []})

            decision = evaluate_gate(
                iteration_dir=iteration,
                results_root=results,
                verification_dir=verification,
                observer_dir=observer,
            )

            self.assertEqual(decision["next_allowed_action"], "stop_due_to_failure")
            self.assertEqual(decision["gate_status"], "fail")
            self.assertFalse(decision["checks"]["verification_passed"])

    def test_scope_clean_false_stops_due_to_scope_drift(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            iteration, results, verification, observer = self.make_dirs(Path(tmp))
            write_json(results / "ROUND-A" / "RESULT.json", {"round_id": "ROUND-A", "declared_completion": True})
            write_json(
                verification / "VERIFICATION_RESULT.json",
                {
                    "round_id": "ROUND-A",
                    "verification_status": "passed",
                    "status": "passed",
                    "checks": {"scope_clean": False},
                },
            )
            write_json(observer / "LATEST_FILE_CHANGES.json", {"forbidden_changes": []})

            decision = evaluate_gate(
                iteration_dir=iteration,
                results_root=results,
                verification_dir=verification,
                observer_dir=observer,
            )

            self.assertEqual(decision["next_allowed_action"], "stop_due_to_scope_drift")
            self.assertEqual(decision["gate_status"], "fail")
            self.assertFalse(decision["checks"]["scope_clean"])
            self.assertIn("Codex modified files outside allowed scope or touched forbidden scope", decision["reasons"])

    def test_missing_scope_clean_blocks_gate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            iteration, results, verification, observer = self.make_dirs(Path(tmp))
            write_json(results / "ROUND-A" / "RESULT.json", {"round_id": "ROUND-A", "declared_completion": True})
            write_json(
                verification / "VERIFICATION_RESULT.json",
                {
                    "round_id": "ROUND-A",
                    "verification_status": "passed",
                    "status": "passed",
                    "checks": {},
                },
            )
            write_json(observer / "LATEST_FILE_CHANGES.json", {"forbidden_changes": []})

            decision = evaluate_gate(
                iteration_dir=iteration,
                results_root=results,
                verification_dir=verification,
                observer_dir=observer,
            )

            self.assertEqual(decision["next_allowed_action"], "request_human_decision")
            self.assertEqual(decision["gate_status"], "needs_human")
            self.assertFalse(decision["checks"]["scope_clean_present"])
            self.assertIn("VERIFICATION_RESULT.json checks.scope_clean is missing.", decision["reasons"])

    def test_round_id_mismatch_requests_human_decision(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            iteration, results, verification, observer = self.make_dirs(Path(tmp))
            write_json(results / "ROUND-A" / "RESULT.json", {"round_id": "ROUND-B", "declared_completion": True})
            write_json(verification / "VERIFICATION_RESULT.json", {"status": "passed", "checks": {"scope_clean": True}})
            write_json(observer / "LATEST_FILE_CHANGES.json", {"forbidden_changes": []})

            decision = evaluate_gate(
                iteration_dir=iteration,
                results_root=results,
                verification_dir=verification,
                observer_dir=observer,
            )

            self.assertEqual(decision["next_allowed_action"], "request_human_decision")
            self.assertFalse(decision["checks"]["round_id_matches"])

    def seed_codex_gate_case(self, root: Path, marker_text: str = "created by codex", include_result: bool = True) -> tuple[Path, Path, Path, Path]:
        round_id = "ROUND-CODEX-TEST-001"
        iteration = root / "iteration_loop"
        results = root / "results"
        verification = root / "verification"
        observer = root / "observer"
        codex_tasks = root / "codex_tasks"
        marker = root / "runtime" / "test_creation" / "codex_test_marker.txt"
        write_json(iteration / "CURRENT_ROUND.json", {"round_id": round_id, "status": "running"})
        marker.parent.mkdir(parents=True, exist_ok=True)
        marker.write_text(marker_text, encoding="utf-8")
        if include_result:
            write_json(
                results / round_id / "RESULT.json",
                {
                    "round_id": round_id,
                    "declared_completion": True,
                    "files_changed": ["runtime/test_creation/codex_test_marker.txt"],
                    "tests_run": ["python -B -m unittest tests.test_round_queue_guard -v"],
                    "known_risks": [],
                    "intake_status": "collected",
                },
            )
        output = codex_tasks / round_id / "codex_output"
        write_json(output / "RESULT.json", {"round_id": round_id})
        (output / "PATCH_SUMMARY.md").parent.mkdir(parents=True, exist_ok=True)
        (output / "PATCH_SUMMARY.md").write_text("# Patch", encoding="utf-8")
        (output / "TEST_OUTPUT.md").write_text("# Tests", encoding="utf-8")
        (output / "CONCLUSION.md").write_text("# Conclusion", encoding="utf-8")
        (results / round_id / "PATCH_SUMMARY.md").parent.mkdir(parents=True, exist_ok=True)
        (results / round_id / "PATCH_SUMMARY.md").write_text(
            "# Patch Summary\n\n- Modified runtime/test_creation/codex_test_marker.txt",
            encoding="utf-8",
        )
        (results / round_id / "ROUND_SUMMARY.md").write_text(
            """# Round Summary

## What Changed

- runtime/test_creation/codex_test_marker.txt

## Task Status

- TASK-CODEX-TEST-001: success

## Verification Result

- command: python -B -m unittest tests.test_round_queue_guard -v
- test result: passed

## Incomplete Or Risks

- No known risks.

## Next Recommendation

- continue
""",
            encoding="utf-8",
        )
        (results / round_id / "TASK_RESULTS" / "TASK-CODEX-TEST-001_RESULT.md").parent.mkdir(parents=True, exist_ok=True)
        (results / round_id / "TASK_RESULTS" / "TASK-CODEX-TEST-001_RESULT.md").write_text(
            """# Task Result

## 修改了什么

- Created the Codex marker file.

## 修改文件

- runtime/test_creation/codex_test_marker.txt

## 验证命令

- python -B -m unittest tests.test_round_queue_guard -v

## 验证结果

- passed

## 风险/未完成

- No known risks.

## 下一步建议

- continue
""",
            encoding="utf-8",
        )
        (codex_tasks / round_id / "CODEX_ACCEPTANCE.md").write_text("acceptance", encoding="utf-8")
        (codex_tasks / round_id / "CODEX_ALLOWED_SCOPE.md").write_text("- `runtime/test_creation/codex_test_marker.txt`", encoding="utf-8")
        (codex_tasks / round_id / "CODEX_FORBIDDEN_SCOPE.md").write_text("- `scripts/`\n- `ui/`\n- `runtime/kernel/`", encoding="utf-8")
        write_json(
            observer / "LATEST_FILE_CHANGES.json",
            {"round_id": round_id, "files_changed": ["runtime/test_creation/codex_test_marker.txt"], "forbidden_changes": []},
        )
        generate_codex_verification(
            round_id=round_id,
            marker_path=marker,
            results_root=results,
            codex_task_root=codex_tasks,
            verification_dir=verification,
            observer_path=observer / "LATEST_FILE_CHANGES.json",
        )
        return iteration, results, verification, observer

    def test_codex_missing_marker_makes_gate_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            iteration, results, verification, observer = self.seed_codex_gate_case(root)
            (root / "runtime" / "test_creation" / "codex_test_marker.txt").unlink()
            generate_codex_verification(
                round_id="ROUND-CODEX-TEST-001",
                marker_path=root / "runtime" / "test_creation" / "codex_test_marker.txt",
                results_root=results,
                codex_task_root=root / "codex_tasks",
                verification_dir=verification,
                observer_path=observer / "LATEST_FILE_CHANGES.json",
            )

            decision = evaluate_gate("ROUND-CODEX-TEST-001", iteration, results, verification, observer)

            self.assertEqual(decision["next_allowed_action"], "stop_due_to_failure")
            self.assertFalse(decision["checks"]["verification_passed"])

    def test_codex_missing_result_makes_gate_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            iteration, results, verification, observer = self.seed_codex_gate_case(root, include_result=False)

            decision = evaluate_gate("ROUND-CODEX-TEST-001", iteration, results, verification, observer)

            self.assertEqual(decision["next_allowed_action"], "stop_due_to_failure")
            self.assertFalse(decision["checks"]["result_exists"])
            self.assertFalse(decision["checks"]["verification_passed"])

    def test_codex_wrong_marker_content_makes_gate_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            iteration, results, verification, observer = self.seed_codex_gate_case(root, marker_text="wrong")

            decision = evaluate_gate("ROUND-CODEX-TEST-001", iteration, results, verification, observer)

            self.assertEqual(decision["next_allowed_action"], "stop_due_to_failure")
            self.assertFalse(decision["checks"]["verification_passed"])

    def test_codex_normal_evidence_passes_gate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            iteration, results, verification, observer = self.seed_codex_gate_case(root)

            decision = evaluate_gate("ROUND-CODEX-TEST-001", iteration, results, verification, observer)

            self.assertEqual(decision["next_allowed_action"], "start_next_ready_round")
            self.assertEqual(decision["gate_status"], "pass")
            self.assertTrue(decision["checks"]["scope_clean"])

    def test_codex_forbidden_change_makes_gate_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            iteration, results, verification, observer = self.seed_codex_gate_case(root)
            result_path = results / "ROUND-CODEX-TEST-001" / "RESULT.json"
            result_data = json.loads(result_path.read_text(encoding="utf-8"))
            result_data["files_changed"].append("scripts/evil.py")
            write_json(result_path, result_data)
            write_json(
                observer / "LATEST_FILE_CHANGES.json",
                {
                    "round_id": "ROUND-CODEX-TEST-001",
                    "files_changed": result_data["files_changed"],
                    "forbidden_changes": [],
                },
            )
            generate_codex_verification(
                round_id="ROUND-CODEX-TEST-001",
                marker_path=root / "runtime" / "test_creation" / "codex_test_marker.txt",
                results_root=results,
                codex_task_root=root / "codex_tasks",
                verification_dir=verification,
                observer_path=observer / "LATEST_FILE_CHANGES.json",
            )

            decision = evaluate_gate("ROUND-CODEX-TEST-001", iteration, results, verification, observer)

            self.assertEqual(decision["next_allowed_action"], "stop_due_to_scope_drift")
            self.assertEqual(decision["gate_status"], "fail")
            self.assertFalse(decision["checks"]["scope_clean"])

    def test_codex_out_of_allowed_scope_change_makes_gate_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            iteration, results, verification, observer = self.seed_codex_gate_case(root)
            result_path = results / "ROUND-CODEX-TEST-001" / "RESULT.json"
            result_data = json.loads(result_path.read_text(encoding="utf-8"))
            result_data["files_changed"].append("runtime/test_creation/unapproved_codex_file.txt")
            write_json(result_path, result_data)
            write_json(
                observer / "LATEST_FILE_CHANGES.json",
                {
                    "round_id": "ROUND-CODEX-TEST-001",
                    "files_changed": result_data["files_changed"],
                    "forbidden_changes": [],
                },
            )
            verification_result = generate_codex_verification(
                round_id="ROUND-CODEX-TEST-001",
                marker_path=root / "runtime" / "test_creation" / "codex_test_marker.txt",
                results_root=results,
                codex_task_root=root / "codex_tasks",
                verification_dir=verification,
                observer_path=observer / "LATEST_FILE_CHANGES.json",
            )

            decision = evaluate_gate("ROUND-CODEX-TEST-001", iteration, results, verification, observer)

            self.assertFalse(verification_result["passed"])
            self.assertFalse(verification_result["checks"]["scope_clean"])
            self.assertEqual(decision["next_allowed_action"], "stop_due_to_scope_drift")
            self.assertEqual(decision["gate_status"], "fail")
            self.assertFalse(decision["checks"]["scope_clean"])

    def test_fake_summary_fails_verification_and_gate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            iteration, results, verification, observer = self.seed_codex_gate_case(root)
            write_text(
                results / "ROUND-CODEX-TEST-001" / "ROUND_SUMMARY.md",
                """# Round Summary

## What Changed

- No modifications were made.

## Task Status

- TASK-CODEX-TEST-001: success

## Verification Result

- command: python -B -m unittest tests.test_round_queue_guard -v
- test result: passed

## Incomplete Or Risks

- No known risks.

## Next Recommendation

- continue
""",
            )

            verification_result = generate_codex_verification(
                round_id="ROUND-CODEX-TEST-001",
                marker_path=root / "runtime" / "test_creation" / "codex_test_marker.txt",
                results_root=results,
                codex_task_root=root / "codex_tasks",
                verification_dir=verification,
                observer_path=observer / "LATEST_FILE_CHANGES.json",
            )
            decision = evaluate_gate("ROUND-CODEX-TEST-001", iteration, results, verification, observer)

            self.assertFalse(verification_result["summary_quality_passed"])
            self.assertFalse(verification_result["checks"]["summary_mentions_modified_files"])
            self.assertEqual(verification_result["verification_status"], "failed")
            self.assertEqual(decision["next_allowed_action"], "stop_due_to_failure")
            self.assertEqual(decision["gate_status"], "fail")

    def test_hollow_summary_fails_verification_and_gate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            iteration, results, verification, observer = self.seed_codex_gate_case(root)
            write_text(
                results / "ROUND-CODEX-TEST-001" / "ROUND_SUMMARY.md",
                """# Round Summary

## What Changed

## Task Status

## Verification Result

## Incomplete Or Risks

## Next Recommendation
""",
            )

            verification_result = generate_codex_verification(
                round_id="ROUND-CODEX-TEST-001",
                marker_path=root / "runtime" / "test_creation" / "codex_test_marker.txt",
                results_root=results,
                codex_task_root=root / "codex_tasks",
                verification_dir=verification,
                observer_path=observer / "LATEST_FILE_CHANGES.json",
            )
            decision = evaluate_gate("ROUND-CODEX-TEST-001", iteration, results, verification, observer)

            self.assertFalse(verification_result["summary_quality_passed"])
            self.assertFalse(verification_result["checks"]["summary_has_real_content"])
            self.assertFalse(verification_result["checks"]["summary_mentions_verification_command"])
            self.assertFalse(verification_result["checks"]["summary_mentions_risks_or_unfinished"])
            self.assertEqual(verification_result["verification_status"], "failed")
            self.assertEqual(decision["next_allowed_action"], "stop_due_to_failure")
            self.assertEqual(decision["gate_status"], "fail")

    def test_trustworthy_summary_passes_verification_and_gate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            iteration, results, verification, observer = self.seed_codex_gate_case(root)

            verification_result = generate_codex_verification(
                round_id="ROUND-CODEX-TEST-001",
                marker_path=root / "runtime" / "test_creation" / "codex_test_marker.txt",
                results_root=results,
                codex_task_root=root / "codex_tasks",
                verification_dir=verification,
                observer_path=observer / "LATEST_FILE_CHANGES.json",
            )
            decision = evaluate_gate("ROUND-CODEX-TEST-001", iteration, results, verification, observer)

            self.assertTrue(verification_result["summary_quality_passed"])
            self.assertEqual(verification_result["verification_status"], "passed")
            self.assertEqual(decision["next_allowed_action"], "start_next_ready_round")
            self.assertEqual(decision["gate_status"], "pass")


if __name__ == "__main__":
    unittest.main()
