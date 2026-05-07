from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.codex_verification_generator import REQUIRED_TASK_RESULT_SECTIONS
from scripts.round_queue_runner import (
    DEFAULT_AUTO_LOOP_MAX_ROUNDS,
    ROOT,
    build_execution_command,
    build_local_action_command,
    build_local_safe_command,
    apply_api_decision,
    load_api_judgment_result,
    reconcile_completed_running_rounds,
    run_auto_advance,
    run_auto_goal_chain,
    run_auto_loop,
    run_api_judgment_only,
    run_once,
    write_api_decision_log,
)


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def write_package(root: Path, round_id: str) -> Path:
    package = root / round_id
    package.mkdir(parents=True, exist_ok=True)
    (package / "ROUND_GOAL.md").write_text(f"# {round_id}\n\nGoal", encoding="utf-8")
    (package / "TASK_LIST.md").write_text("- execution\n- test\n- acceptance", encoding="utf-8")
    (package / "ALLOWED_SCOPE.md").write_text("- ui/*", encoding="utf-8")
    (package / "FORBIDDEN_SCOPE.md").write_text("- scripts/execution_engine_switch.py", encoding="utf-8")
    (package / "VERIFICATION_PLAN.md").write_text("- run checks", encoding="utf-8")
    (package / "ACCEPTANCE_CRITERIA.md").write_text("- accepted", encoding="utf-8")
    return package


def write_action_package(package: Path, target_name: str, task_id: str = "TASK-LOCAL-ACTION") -> Path:
    action_package = package / "ACTION_PACKAGE.json"
    write_json(
        action_package,
        {
            "round_id": package.name,
            "task_id": task_id,
            "execution_mode": "local_action",
            "actions": [
                {
                    "action_id": "ACTION-001",
                    "action_type": "write_file",
                    "target_path": f"runtime/test_creation/{target_name}",
                    "content": "ROUND-SYS-006 local action runner integration passed",
                }
            ],
        },
    )
    return action_package


def standard_task_result(file_path: str, verification_command: str) -> str:
    section_values = {
        REQUIRED_TASK_RESULT_SECTIONS[0]: "Created the Codex marker file.",
        REQUIRED_TASK_RESULT_SECTIONS[1]: file_path,
        REQUIRED_TASK_RESULT_SECTIONS[2]: verification_command,
        REQUIRED_TASK_RESULT_SECTIONS[3]: "passed",
        REQUIRED_TASK_RESULT_SECTIONS[4]: "No known risks.",
        REQUIRED_TASK_RESULT_SECTIONS[5]: "continue",
    }
    body = "\n\n".join(f"## {section}\n\n- {value}" for section, value in section_values.items())
    return f"# Task Result\n\n{body}\n"


def mark_codex_package(package: Path) -> None:
    write_json(
        package / "STATUS.json",
        {
            "round_id": package.name,
            "status": "ready",
            "execution_mode": "codex",
            "task_id": "TASK-CODEX-UNIT",
        },
    )
    (package / "TASK_LIST.md").write_text("- TASK-CODEX-UNIT\n- execution_mode: codex", encoding="utf-8")


class RoundQueueRunnerTests(unittest.TestCase):
    def test_no_ready_round_does_not_crash(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            write_json(queue, {"rounds": [{"id": "ROUND-A", "status": "blocked", "depends_on": []}]})

            result = run_once(queue_path=queue, iteration_dir=iteration, results_root=root / "results")

            self.assertEqual(result["status"], "idle")
            self.assertTrue((iteration / "AUTO_ADVANCE_RESULT.json").exists())

    def test_reconcile_completed_running_round_accepts_round_with_gate_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            results = root / "results"
            round_id = "ROUND-CODEX-STUCK"
            write_json(
                queue,
                {
                    "rounds": [
                        {
                            "id": round_id,
                            "round_id": round_id,
                            "status": "running",
                            "execution_mode": "codex",
                            "depends_on": [],
                        }
                    ]
                },
            )
            write_json(iteration / "CURRENT_ROUND.json", {"round_id": round_id, "status": "running"})
            write_json(
                results / round_id / "GATE_DECISION.json",
                {
                    "round_id": round_id,
                    "gate_status": "pass",
                    "next_allowed_action": "start_next_ready_round",
                },
            )

            updates = reconcile_completed_running_rounds(
                queue_path=queue,
                iteration_dir=iteration,
                results_root=results,
            )
            updated_queue = json.loads(queue.read_text(encoding="utf-8"))
            current = json.loads((iteration / "CURRENT_ROUND.json").read_text(encoding="utf-8"))

            self.assertEqual(updates[0]["status"], "accepted")
            self.assertEqual(updated_queue["rounds"][0]["status"], "accepted")
            self.assertEqual(current["status"], "accepted")

    def test_api_judgment_only_generates_context_without_mutating_queue(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            round_id = "ROUND-API-JUDGMENT"
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            results = root / "results"
            verification = root / "verification"
            api_context = root / "api_context"
            write_json(iteration / "CURRENT_ROUND.json", {"round_id": round_id})
            write_json(
                queue,
                {
                    "rounds": [
                        {
                            "id": round_id,
                            "round_id": round_id,
                            "status": "ready",
                            "execution_mode": "codex",
                            "task_id": "TASK-API-JUDGMENT",
                            "path": "workbench_execution_queue/ROUND-API-JUDGMENT",
                            "depends_on": [],
                        }
                    ]
                },
            )
            original_queue = queue.read_text(encoding="utf-8")
            archive = results / round_id
            write_json(archive / "RESULT.json", {"round_id": round_id, "task_id": "TASK-API-JUDGMENT", "status": "collected", "declared_completion": True})
            (archive / "ROUND_SUMMARY.md").parent.mkdir(parents=True, exist_ok=True)
            (archive / "ROUND_SUMMARY.md").write_text("# Summary", encoding="utf-8")
            (archive / "TEST_OUTPUT.md").write_text("# Tests\n\nOK", encoding="utf-8")
            write_json(verification / "VERIFICATION_RESULT.json", {"round_id": round_id, "verification_status": "passed", "checks": {"scope_clean": True}})
            write_json(verification / "GATE_DECISION.json", {"round_id": round_id, "gate_status": "pass", "next_allowed_action": "continue", "reasons": []})

            with patch("scripts.round_queue_runner.run_once") as run_once_mock:
                result = run_api_judgment_only(
                    round_id=round_id,
                    queue_path=queue,
                    iteration_dir=iteration,
                    results_root=results,
                    verification_dir=verification,
                    api_context_dir=api_context,
                )

            run_once_mock.assert_not_called()
            self.assertEqual(queue.read_text(encoding="utf-8"), original_queue)
            self.assertEqual(result["status"], "api_judgment_only")
            self.assertTrue((api_context / "API_CONTEXT_PACK.json").exists())
            self.assertTrue((api_context / "API_CONTEXT_PACK.md").exists())
            self.assertTrue((api_context / "API_JUDGMENT_PROMPT.md").exists())
            self.assertTrue((iteration / "AUTO_ADVANCE_RESULT.json").exists())

    def test_load_api_judgment_result_reads_existing_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            api_context = root / "api_context"
            write_json(
                api_context / "API_JUDGMENT_RESULT.json",
                {
                    "decision": "continue",
                    "reason": "Gate passed and risk is low.",
                    "confidence": 0.82,
                    "risk_level": "low",
                    "recommended_next_action": "start_next_ready_round",
                    "required_files": [],
                    "forbidden_actions": [],
                },
            )

            result = load_api_judgment_result(api_context_dir=api_context)

            self.assertEqual(result["status"], "loaded")
            self.assertTrue(result["available"])
            self.assertFalse(result["blocked"])
            self.assertEqual(result["decision"], "continue")
            self.assertEqual(result["confidence"], 0.82)
            self.assertEqual(result["risk_level"], "low")
            self.assertEqual(result["recommended_next_action"], "start_next_ready_round")

    def test_load_api_judgment_result_missing_file_falls_back(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            result = load_api_judgment_result(api_context_dir=root / "api_context")

            self.assertEqual(result["status"], "missing")
            self.assertFalse(result["available"])
            self.assertFalse(result["blocked"])
            self.assertEqual(result["decision"], "")
            self.assertIn("falling back", result["reason"])

    def test_load_api_judgment_result_invalid_json_blocks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            api_context = root / "api_context"
            api_context.mkdir(parents=True, exist_ok=True)
            (api_context / "API_JUDGMENT_RESULT.json").write_text("{bad json", encoding="utf-8")

            result = load_api_judgment_result(api_context_dir=api_context)

            self.assertEqual(result["status"], "blocked")
            self.assertFalse(result["available"])
            self.assertTrue(result["blocked"])
            self.assertEqual(result["decision"], "")
            self.assertIn("could not be parsed", result["reason"])

    def test_apply_api_decision_maps_known_decisions(self) -> None:
        base_gate = {
            "round_id": "ROUND-API",
            "gate_status": "pass",
            "next_allowed_action": "start_next_ready_round",
            "reasons": [],
        }
        expected = {
            "continue": "start_next_ready_round",
            "retry": "retry_current_round",
            "supplement_task": "create_followup_task",
            "supplement_round": "create_followup_round",
            "stop": "stop_due_to_api_decision",
        }

        for decision, action in expected.items():
            with self.subTest(decision=decision):
                result = apply_api_decision(
                    base_gate,
                    {
                        "status": "loaded",
                        "available": True,
                        "blocked": False,
                        "decision": decision,
                        "confidence": 0.8,
                        "risk_level": "low",
                        "recommended_next_action": action,
                    },
                )
                self.assertEqual(result["next_allowed_action"], action)
                self.assertTrue(result["api_decision_applied"])

    def test_apply_api_decision_does_not_override_gate_fail(self) -> None:
        failed_gate = {
            "round_id": "ROUND-API",
            "gate_status": "fail",
            "next_allowed_action": "stop_due_to_failure",
            "reasons": ["Verification failed."],
        }

        result = apply_api_decision(
            failed_gate,
            {
                "status": "loaded",
                "available": True,
                "blocked": False,
                "decision": "continue",
                "confidence": 1.0,
                "risk_level": "low",
                "recommended_next_action": "start_next_ready_round",
            },
        )

        self.assertEqual(result["next_allowed_action"], "stop_due_to_failure")
        self.assertEqual(result["gate_status"], "fail")
        self.assertFalse(result["api_decision_applied"])

    def test_apply_api_decision_does_not_override_scope_drift(self) -> None:
        gate = {
            "round_id": "ROUND-API",
            "gate_status": "fail",
            "next_allowed_action": "stop_due_to_scope_drift",
            "reasons": ["Codex modified files outside allowed scope."],
        }

        result = apply_api_decision(
            gate,
            {
                "status": "loaded",
                "available": True,
                "blocked": False,
                "decision": "continue",
                "confidence": 0.99,
                "risk_level": "low",
                "recommended_next_action": "start_next_ready_round",
            },
        )

        self.assertEqual(result["next_allowed_action"], "stop_due_to_scope_drift")
        self.assertFalse(result["api_decision_applied"])
        self.assertIn("higher priority", result["api_decision_reason"])

    def test_apply_api_decision_does_not_override_verification_failure(self) -> None:
        gate = {
            "round_id": "ROUND-API",
            "gate_status": "fail",
            "next_allowed_action": "stop_due_to_failure",
            "reasons": ["Verification failed."],
        }

        result = apply_api_decision(
            gate,
            {
                "status": "loaded",
                "available": True,
                "blocked": False,
                "decision": "continue",
                "confidence": 0.99,
                "risk_level": "low",
                "recommended_next_action": "start_next_ready_round",
            },
        )

        self.assertEqual(result["next_allowed_action"], "stop_due_to_failure")
        self.assertFalse(result["api_decision_applied"])
        self.assertIn("higher priority", result["api_decision_reason"])

    def test_apply_api_decision_does_not_override_summary_quality_failure(self) -> None:
        gate = {
            "round_id": "ROUND-API",
            "gate_status": "fail",
            "next_allowed_action": "stop_due_to_summary_quality",
            "reasons": ["Codex summary quality check failed."],
        }

        result = apply_api_decision(
            gate,
            {
                "status": "loaded",
                "available": True,
                "blocked": False,
                "decision": "continue",
                "confidence": 0.99,
                "risk_level": "low",
                "recommended_next_action": "start_next_ready_round",
            },
        )

        self.assertEqual(result["next_allowed_action"], "stop_due_to_summary_quality")
        self.assertFalse(result["api_decision_applied"])
        self.assertIn("higher priority", result["api_decision_reason"])

    def test_apply_api_decision_rejects_unknown_decision(self) -> None:
        base_gate = {
            "round_id": "ROUND-API",
            "gate_status": "pass",
            "next_allowed_action": "start_next_ready_round",
            "reasons": [],
        }

        result = apply_api_decision(
            base_gate,
            {
                "status": "loaded",
                "available": True,
                "blocked": False,
                "decision": "do_anything",
                "confidence": 0.7,
                "risk_level": "medium",
                "recommended_next_action": "do_anything",
            },
        )

        self.assertEqual(result["next_allowed_action"], "request_human_decision")
        self.assertEqual(result["gate_status"], "needs_human")
        self.assertFalse(result["api_decision_applied"])
        self.assertIn("Unknown API decision", result["reasons"][0])

    def test_write_api_decision_log_records_complete_entry(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            api_context = root / "api_context"
            api_result = apply_api_decision(
                {
                    "round_id": "ROUND-API",
                    "gate_status": "pass",
                    "next_allowed_action": "start_next_ready_round",
                    "reasons": [],
                },
                {
                    "status": "loaded",
                    "available": True,
                    "blocked": False,
                    "decision": "retry",
                    "confidence": 0.76,
                    "risk_level": "medium",
                    "recommended_next_action": "retry_current_round",
                },
            )

            log = write_api_decision_log("ROUND-API", api_result, api_context_dir=api_context)

            self.assertEqual(log["status"], "logged")
            self.assertTrue((api_context / "API_DECISION_LOG.json").exists())
            entry = log["latest"]
            self.assertEqual(entry["round_id"], "ROUND-API")
            self.assertEqual(entry["decision"], "retry")
            self.assertEqual(entry["confidence"], 0.76)
            self.assertEqual(entry["risk_level"], "medium")
            self.assertEqual(entry["applied_action"], "retry_current_round")
            self.assertIn("timestamp", entry)

    def test_write_api_decision_log_appends_entries(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            api_context = root / "api_context"
            first = apply_api_decision(
                {
                    "round_id": "ROUND-API-1",
                    "gate_status": "pass",
                    "next_allowed_action": "start_next_ready_round",
                    "reasons": [],
                },
                {
                    "status": "loaded",
                    "available": True,
                    "blocked": False,
                    "decision": "continue",
                    "confidence": 0.9,
                    "risk_level": "low",
                    "recommended_next_action": "start_next_ready_round",
                },
            )
            second = apply_api_decision(
                {
                    "round_id": "ROUND-API-2",
                    "gate_status": "pass",
                    "next_allowed_action": "start_next_ready_round",
                    "reasons": [],
                },
                {
                    "status": "loaded",
                    "available": True,
                    "blocked": False,
                    "decision": "stop",
                    "confidence": 0.6,
                    "risk_level": "high",
                    "recommended_next_action": "stop_due_to_api_decision",
                },
            )

            write_api_decision_log("ROUND-API-1", first, api_context_dir=api_context)
            log = write_api_decision_log("ROUND-API-2", second, api_context_dir=api_context)

            self.assertEqual(len(log["entries"]), 2)
            self.assertEqual(log["entries"][0]["round_id"], "ROUND-API-1")
            self.assertEqual(log["entries"][1]["round_id"], "ROUND-API-2")
            self.assertEqual(log["latest"]["applied_action"], "stop_due_to_api_decision")

    def test_ready_round_starts_and_writes_current_round(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = write_package(root / "packages", "ROUND-A")
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            write_json(
                queue,
                {
                    "rounds": [
                        {"id": "ROUND-A", "status": "ready", "path": str(package), "depends_on": []}
                    ]
                },
            )
            write_json(root / "results" / "ROUND-A" / "RESULT.json", {"status": "passed"})

            result = run_once(queue_path=queue, iteration_dir=iteration, results_root=root / "results")
            queue_after = json.loads(queue.read_text(encoding="utf-8"))
            current = json.loads((iteration / "CURRENT_ROUND.json").read_text(encoding="utf-8"))

            self.assertEqual(result["status"], "started")
            self.assertEqual(result["mode"], "prepare_only")
            self.assertEqual(result["round_id"], "ROUND-A")
            self.assertTrue(result["result_exists"])
            self.assertEqual(queue_after["current_round"], "ROUND-A")
            self.assertEqual(queue_after["rounds"][0]["status"], "running")
            self.assertEqual(current["round_id"], "ROUND-A")
            self.assertTrue((iteration / "CODEX_TASK_BRIEF.md").exists())
            self.assertTrue((iteration / "NEXT_ALLOWED_ACTION.md").exists())
            self.assertTrue((iteration / "AUTO_ADVANCE_RESULT.md").exists())
            self.assertTrue((iteration / "EXECUTION_REQUEST.json").exists())

    def test_target_round_id_starts_requested_ready_round(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            old_package = write_package(root / "packages", "ROUND-AUTO-OLD")
            target_package = write_package(root / "packages", "ROUND-CODEX-TARGET")
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            write_json(
                queue,
                {
                    "current_round": "ROUND-CODEX-RUNNING-OLD",
                    "rounds": [
                        {"id": "ROUND-CODEX-RUNNING-OLD", "status": "running", "path": str(old_package), "depends_on": []},
                        {"id": "ROUND-AUTO-OLD", "status": "ready", "path": str(old_package), "depends_on": []},
                        {"id": "ROUND-CODEX-TARGET", "status": "ready", "path": str(target_package), "depends_on": []},
                    ],
                },
            )

            result = run_once(
                queue_path=queue,
                iteration_dir=iteration,
                results_root=root / "results",
                target_round_id="ROUND-CODEX-TARGET",
            )
            queue_after = json.loads(queue.read_text(encoding="utf-8"))

            self.assertEqual(result["status"], "started")
            self.assertEqual(result["round_id"], "ROUND-CODEX-TARGET")
            self.assertEqual(queue_after["current_round"], "ROUND-CODEX-TARGET")
            self.assertEqual(queue_after["rounds"][1]["status"], "ready")
            self.assertEqual(queue_after["rounds"][2]["status"], "running")
            self.assertEqual(result["execution_result"]["status"], "prepare_only")

    def test_execution_command_uses_task_id_from_task_list(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = write_package(root / "packages", "ROUND-A")
            (package / "TASK_LIST.md").write_text("- TASK-SYS-003-EXECUTE\n- test", encoding="utf-8")
            command = build_execution_command({"id": "ROUND-A", "path": str(package)}, iteration_dir=root / "iteration")

            self.assertIn("TASK-SYS-003-EXECUTE", command)
            self.assertIn("--prompt-path", command)

    def test_execute_mode_can_call_execution_bridge_and_collect_result(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = write_package(root / "packages", "ROUND-A")
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            write_json(
                queue,
                {"rounds": [{"id": "ROUND-A", "status": "ready", "path": str(package), "depends_on": []}]},
            )

            with patch("scripts.round_queue_runner.subprocess.run") as mocked_run:
                mocked_run.return_value.returncode = 0
                mocked_run.return_value.stdout = "ok"
                mocked_run.return_value.stderr = ""

                result = run_once(
                    queue_path=queue,
                    iteration_dir=iteration,
                    results_root=root / "results",
                    execution_root=root / "execution_engine",
                    verification_dir=root / "verification",
                    observer_dir=root / "observer",
                    mode="execute",
                    gate_after_execute=False,
                )

            self.assertEqual(result["execution_result"]["status"], "execution_called")
            self.assertEqual(result["collected_result"]["status"], "missing_result")
            self.assertTrue((root / "results" / "ROUND-A" / "RESULT.json").exists())
            self.assertTrue(mocked_run.called)
            self.assertTrue((iteration / "EXECUTION_ENGINE_RESULT.json").exists())

    def test_execute_mode_dry_run_does_not_call_subprocess(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = write_package(root / "packages", "ROUND-A")
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            write_json(
                queue,
                {"rounds": [{"id": "ROUND-A", "status": "ready", "path": str(package), "depends_on": []}]},
            )

            with patch("scripts.round_queue_runner.subprocess.run") as mocked_run:
                result = run_once(
                    queue_path=queue,
                    iteration_dir=iteration,
                    results_root=root / "results",
                    execution_root=root / "execution_engine",
                    verification_dir=root / "verification",
                    observer_dir=root / "observer",
                    mode="execute",
                    dry_run=True,
                )

            self.assertEqual(result["execution_result"]["status"], "dry_run")
            self.assertFalse(mocked_run.called)
            request = json.loads((iteration / "EXECUTION_REQUEST.json").read_text(encoding="utf-8"))
            self.assertTrue(request["dry_run"])

    def test_prepare_only_codex_generates_task_package_without_calling_codex(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = write_package(root / "packages", "ROUND-CODEX")
            mark_codex_package(package)
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            write_json(
                queue,
                {"rounds": [{"id": "ROUND-CODEX", "status": "ready", "path": str(package), "depends_on": []}]},
            )

            with patch("scripts.round_queue_runner.prepare_or_execute_codex") as adapter:
                result = run_once(
                    queue_path=queue,
                    iteration_dir=iteration,
                    results_root=root / "results",
                    execution_root=root / "execution_engine",
                    verification_dir=root / "verification",
                    observer_dir=root / "observer",
                    mode="prepare_only",
                )

            adapter.assert_not_called()
            self.assertEqual(result["execution_result"]["status"], "prepare_only")
            self.assertEqual(result["execution_result"]["execution_mode"], "codex")
            package_result = result["execution_result"]["package_result"]
            self.assertEqual(package_result["status"], "codex_task_package_generated")
            self.assertTrue((ROOT / "runtime" / "codex_tasks" / "ROUND-CODEX" / "CODEX_TASK_BRIEF.md").exists())

    def test_execute_dry_run_codex_generates_request_without_calling_real_codex(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = write_package(root / "packages", "ROUND-CODEX")
            mark_codex_package(package)
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            write_json(
                queue,
                {"rounds": [{"id": "ROUND-CODEX", "status": "ready", "path": str(package), "depends_on": []}]},
            )

            with patch("scripts.codex_cli_adapter.subprocess.run") as cli_run:
                with patch("scripts.codex_cli_adapter.shutil.which", return_value="C:/bin/codex.exe"):
                    result = run_once(
                        queue_path=queue,
                        iteration_dir=iteration,
                        results_root=root / "results",
                        execution_root=root / "execution_engine",
                        verification_dir=root / "verification",
                        observer_dir=root / "observer",
                        mode="execute",
                        dry_run=True,
                        gate_after_execute=False,
                    )

            cli_run.assert_not_called()
            self.assertEqual(result["execution_result"]["status"], "dry_run")
            request_path = ROOT / "runtime" / "codex_tasks" / "ROUND-CODEX" / "CODEX_EXECUTION_REQUEST.json"
            self.assertTrue(request_path.exists())
            request = json.loads(request_path.read_text(encoding="utf-8"))
            self.assertTrue(request["dry_run"])
            self.assertEqual(request["round_id"], "ROUND-CODEX")

    def test_execute_codex_missing_cli_blocks_without_crashing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = write_package(root / "packages", "ROUND-CODEX")
            mark_codex_package(package)
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            write_json(
                queue,
                {"rounds": [{"id": "ROUND-CODEX", "status": "ready", "path": str(package), "depends_on": []}]},
            )

            with patch("scripts.codex_cli_adapter.localcache_codex_path", return_value=""), patch(
                "scripts.codex_cli_adapter.shutil.which", return_value=""
            ), patch("scripts.codex_cli_adapter.windowsapps_codex_path", return_value=""):
                result = run_once(
                    queue_path=queue,
                    iteration_dir=iteration,
                    results_root=root / "results",
                    execution_root=root / "execution_engine",
                    verification_dir=root / "verification",
                    observer_dir=root / "observer",
                    mode="execute",
                    gate_after_execute=False,
                )

            self.assertEqual(result["execution_result"]["status"], "blocked")
            self.assertIn("CLI not found", result["execution_result"]["reason"])
            next_action = (iteration / "NEXT_ALLOWED_ACTION.md").read_text(encoding="utf-8")
            self.assertIn("request_human_decision", next_action)

    def test_execute_codex_intakes_standard_output_package(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            round_id = "ROUND-CODEX-INTAKE-OK"
            package = write_package(root / "packages", round_id)
            mark_codex_package(package)
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            write_json(
                queue,
                {"rounds": [{"id": round_id, "status": "ready", "path": str(package), "depends_on": []}]},
            )
            codex_output = ROOT / "runtime" / "codex_tasks" / round_id / "codex_output"
            write_json(
                codex_output / "RESULT.json",
                {
                    "round_id": round_id,
                    "task_id": "TASK-CODEX-UNIT",
                    "declared_completion": True,
                    "files_changed": ["scripts/codex_result_intake.py"],
                    "commands_run": [],
                    "tests_run": ["python -B -m unittest tests.test_codex_result_intake -v"],
                    "known_risks": [],
                },
            )
            (codex_output / "PATCH_SUMMARY.md").write_text("# Patch Summary\n\nCodex output imported.", encoding="utf-8")
            (codex_output / "TEST_OUTPUT.md").write_text("# Test Output\n\nOK", encoding="utf-8")
            (codex_output / "CONCLUSION.md").write_text("# Conclusion\n\nDone", encoding="utf-8")
            (codex_output / "ROUND_SUMMARY.md").write_text("# Round Summary\n\nCodex output imported.", encoding="utf-8")
            (codex_output / "TASK_RESULTS" / "TASK-CODEX-UNIT_RESULT.md").parent.mkdir(parents=True, exist_ok=True)
            (codex_output / "TASK_RESULTS" / "TASK-CODEX-UNIT_RESULT.md").write_text("# Task Result\n\nImported.", encoding="utf-8")

            with patch("scripts.codex_cli_adapter.shutil.which", return_value="C:/bin/codex.exe"):
                with patch("scripts.codex_cli_adapter.subprocess.run") as cli_run:
                    cli_run.return_value.returncode = 0
                    cli_run.return_value.stdout = "codex ok"
                    cli_run.return_value.stderr = ""
                    result = run_once(
                        queue_path=queue,
                        iteration_dir=iteration,
                        results_root=root / "results",
                        execution_root=root / "execution_engine",
                        verification_dir=root / "verification",
                        observer_dir=root / "observer",
                        mode="execute",
                        gate_after_execute=False,
                    )

            self.assertEqual(result["execution_result"]["status"], "codex_execution_completed")
            self.assertEqual(result["collected_result"]["status"], "collected")
            self.assertTrue((root / "results" / round_id / "RESULT.json").exists())
            archived = json.loads((root / "results" / round_id / "RESULT.json").read_text(encoding="utf-8"))
            self.assertEqual(archived["intake_status"], "collected")

    def test_execute_codex_generates_verification_before_gate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            round_id = f"ROUND-CODEX-VERIFY-{root.name.upper()}"
            package = write_package(root / "packages", round_id)
            mark_codex_package(package)
            (package / "ALLOWED_SCOPE.md").write_text("- `runtime/test_creation/codex_test_marker.txt`", encoding="utf-8")
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            verification = root / "verification"
            observer = root / "observer"
            write_json(
                queue,
                {"rounds": [{"id": round_id, "status": "ready", "path": str(package), "depends_on": []}]},
            )
            marker = ROOT / "runtime" / "test_creation" / "codex_test_marker.txt"
            marker.parent.mkdir(parents=True, exist_ok=True)
            marker.write_text("created by codex", encoding="utf-8")
            codex_task = ROOT / "runtime" / "codex_tasks" / round_id
            (codex_task / "CODEX_ACCEPTANCE.md").parent.mkdir(parents=True, exist_ok=True)
            (codex_task / "CODEX_ACCEPTANCE.md").write_text("marker exists", encoding="utf-8")
            (codex_task / "CODEX_FORBIDDEN_SCOPE.md").write_text("- `scripts/`\n- `ui/`\n- `runtime/kernel/`", encoding="utf-8")
            codex_output = codex_task / "codex_output"
            write_json(
                codex_output / "RESULT.json",
                {
                    "round_id": round_id,
                    "task_id": "TASK-CODEX-UNIT",
                    "declared_completion": True,
                    "files_changed": ["runtime/test_creation/codex_test_marker.txt"],
                    "commands_run": [],
                    "tests_run": ["manual"],
                    "known_risks": [],
                },
            )
            (codex_output / "PATCH_SUMMARY.md").write_text(
                "# Patch Summary\n\n- Modified runtime/test_creation/codex_test_marker.txt",
                encoding="utf-8",
            )
            (codex_output / "TEST_OUTPUT.md").write_text("# Test Output\n\nmanual passed", encoding="utf-8")
            (codex_output / "CONCLUSION.md").write_text("# Conclusion", encoding="utf-8")
            (codex_output / "ROUND_SUMMARY.md").write_text(
                """# Round Summary

## What Changed

- runtime/test_creation/codex_test_marker.txt

## Task Status

- TASK-CODEX-UNIT: success

## Verification Result

- command: manual
- test result: passed

## Incomplete Or Risks

- No known risks.

## Next Recommendation

- continue
""",
                encoding="utf-8",
            )
            (codex_output / "TASK_RESULTS" / "TASK-CODEX-UNIT_RESULT.md").parent.mkdir(parents=True, exist_ok=True)
            (codex_output / "TASK_RESULTS" / "TASK-CODEX-UNIT_RESULT.md").write_text(
                standard_task_result("runtime/test_creation/codex_test_marker.txt", "manual"),
                encoding="utf-8",
            )
            write_json(
                observer / "LATEST_FILE_CHANGES.json",
                {"round_id": round_id, "files_changed": ["runtime/test_creation/codex_test_marker.txt"], "forbidden_changes": []},
            )

            with patch("scripts.codex_cli_adapter.shutil.which", return_value="C:/bin/codex.exe"):
                with patch("scripts.codex_cli_adapter.subprocess.run") as cli_run:
                    cli_run.return_value.returncode = 0
                    cli_run.return_value.stdout = "codex ok"
                    cli_run.return_value.stderr = ""
                    result = run_once(
                        queue_path=queue,
                        iteration_dir=iteration,
                        results_root=root / "results",
                        execution_root=root / "execution_engine",
                        verification_dir=verification,
                        observer_dir=observer,
                        mode="execute",
                    )

            verification_result = json.loads((verification / "VERIFICATION_RESULT.json").read_text(encoding="utf-8"))
            self.assertTrue(verification_result["passed"])
            self.assertEqual(verification_result["round_id"], round_id)
            self.assertTrue(verification_result["checks"]["intake_success"])
            self.assertTrue(verification_result["checks"]["scope_clean"])
            self.assertEqual(result["gate_decision"]["gate_status"], "pass")
            self.assertTrue(result["verification_found"])
            self.assertTrue(result["verification_passed"])
            self.assertEqual(result["queue_final_status"], "accepted")

    def test_execute_codex_missing_result_is_blocked_by_intake(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            round_id = "ROUND-CODEX-INTAKE-MISSING"
            package = write_package(root / "packages", round_id)
            mark_codex_package(package)
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            write_json(
                queue,
                {"rounds": [{"id": round_id, "status": "ready", "path": str(package), "depends_on": []}]},
            )
            codex_output = ROOT / "runtime" / "codex_tasks" / round_id / "codex_output"
            (codex_output / "PATCH_SUMMARY.md").parent.mkdir(parents=True, exist_ok=True)
            (codex_output / "PATCH_SUMMARY.md").write_text("# Patch", encoding="utf-8")

            with patch("scripts.codex_cli_adapter.shutil.which", return_value="C:/bin/codex.exe"):
                with patch("scripts.codex_cli_adapter.subprocess.run") as cli_run:
                    cli_run.return_value.returncode = 0
                    cli_run.return_value.stdout = "codex ok"
                    cli_run.return_value.stderr = ""
                    result = run_once(
                        queue_path=queue,
                        iteration_dir=iteration,
                        results_root=root / "results",
                        execution_root=root / "execution_engine",
                        verification_dir=root / "verification",
                        observer_dir=root / "observer",
                        mode="execute",
                        gate_after_execute=False,
                    )

            self.assertEqual(result["collected_result"]["status"], "blocked")
            archived = json.loads((root / "results" / round_id / "RESULT.json").read_text(encoding="utf-8"))
            self.assertFalse(archived["declared_completion"])

    def test_execute_dry_run_can_resume_current_running_round(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = write_package(root / "packages", "ROUND-A")
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            write_json(
                queue,
                {
                    "current_round": "ROUND-A",
                    "rounds": [{"id": "ROUND-A", "status": "running", "path": str(package), "depends_on": []}],
                },
            )

            with patch("scripts.round_queue_runner.subprocess.run") as mocked_run:
                result = run_once(
                    queue_path=queue,
                    iteration_dir=iteration,
                    results_root=root / "results",
                    execution_root=root / "execution_engine",
                    verification_dir=root / "verification",
                    observer_dir=root / "observer",
                    mode="execute",
                    dry_run=True,
                )

            request = json.loads((iteration / "EXECUTION_REQUEST.json").read_text(encoding="utf-8"))
            queue_after = json.loads(queue.read_text(encoding="utf-8"))
            self.assertEqual(result["status"], "started")
            self.assertEqual(result["execution_result"]["status"], "dry_run")
            self.assertFalse(mocked_run.called)
            self.assertTrue(request["dry_run"])
            self.assertEqual(queue_after["rounds"][0]["status"], "blocked")

    def test_execute_mode_unavailable_requests_human_decision_and_is_not_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = write_package(root / "packages", "ROUND-A")
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            write_json(
                queue,
                {"rounds": [{"id": "ROUND-A", "status": "ready", "path": str(package), "depends_on": []}]},
            )

            with patch("scripts.round_queue_runner.subprocess.run", side_effect=OSError("missing executable")):
                result = run_once(
                    queue_path=queue,
                    iteration_dir=iteration,
                    results_root=root / "results",
                    execution_root=root / "execution_engine",
                    verification_dir=root / "verification",
                    observer_dir=root / "observer",
                    mode="execute",
                )
            queue_after = json.loads(queue.read_text(encoding="utf-8"))

            next_action = (iteration / "NEXT_ALLOWED_ACTION.md").read_text(encoding="utf-8")
            self.assertEqual(result["execution_result"]["status"], "execution_unavailable")
            self.assertEqual(result["collected_result"]["status"], "missing_result")
            self.assertEqual(queue_after["rounds"][0]["status"], "blocked")
            self.assertIn("request_human_decision", next_action)

    def test_execute_gate_pass_accepts_and_unlocks_next(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package_a = write_package(root / "packages", "ROUND-A")
            package_b = write_package(root / "packages", "ROUND-B")
            task_dir = root / "execution_engine" / "ROUND-A"
            task_dir.mkdir(parents=True)
            (task_dir / "API_RESPONSE.md").write_text("Completed.", encoding="utf-8")
            write_json(task_dir / "execution_engine_result.json", {"status": "action_applied"})
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            verification = root / "verification"
            observer = root / "observer"
            write_json(
                queue,
                {
                    "rounds": [
                        {"id": "ROUND-A", "status": "ready", "path": str(package_a), "depends_on": []},
                        {"id": "ROUND-B", "status": "blocked", "path": str(package_b), "depends_on": ["ROUND-A"]},
                    ]
                },
            )
            write_json(verification / "VERIFICATION_RESULT.json", {"status": "passed"})
            write_json(observer / "LATEST_FILE_CHANGES.json", {"forbidden_changes": []})

            with patch("scripts.round_queue_runner.subprocess.run") as mocked_run:
                mocked_run.return_value.returncode = 0
                mocked_run.return_value.stdout = "ok"
                mocked_run.return_value.stderr = ""
                result = run_once(
                    queue_path=queue,
                    iteration_dir=iteration,
                    results_root=root / "results",
                    execution_root=root / "execution_engine",
                    verification_dir=verification,
                    observer_dir=observer,
                    mode="execute",
                )
            queue_after = json.loads(queue.read_text(encoding="utf-8"))

            self.assertEqual(result["queue_final_status"], "accepted")
            self.assertEqual(queue_after["rounds"][0]["status"], "accepted")
            self.assertEqual(queue_after["rounds"][1]["status"], "ready")

    def test_execute_gate_pass_applies_api_retry_decision(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = write_package(root / "packages", "ROUND-A")
            task_dir = root / "execution_engine" / "ROUND-A"
            task_dir.mkdir(parents=True)
            (task_dir / "API_RESPONSE.md").write_text("Completed.", encoding="utf-8")
            write_json(task_dir / "execution_engine_result.json", {"status": "action_applied"})
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            verification = root / "verification"
            observer = root / "observer"
            api_context = root / "api_context"
            write_json(queue, {"rounds": [{"id": "ROUND-A", "status": "ready", "path": str(package), "depends_on": []}]})
            write_json(verification / "VERIFICATION_RESULT.json", {"status": "passed"})
            write_json(observer / "LATEST_FILE_CHANGES.json", {"forbidden_changes": []})
            write_json(
                api_context / "API_JUDGMENT_RESULT.json",
                {
                    "decision": "retry",
                    "confidence": 0.9,
                    "risk_level": "low",
                    "recommended_next_action": "fix summary and retry",
                },
            )

            with patch("scripts.round_queue_runner.subprocess.run") as mocked_run:
                mocked_run.return_value.returncode = 0
                mocked_run.return_value.stdout = "ok"
                mocked_run.return_value.stderr = ""
                result = run_once(
                    queue_path=queue,
                    iteration_dir=iteration,
                    results_root=root / "results",
                    execution_root=root / "execution_engine",
                    verification_dir=verification,
                    observer_dir=observer,
                    api_context_dir=api_context,
                    mode="execute",
                )

            queue_after = json.loads(queue.read_text(encoding="utf-8"))
            next_action = (iteration / "NEXT_ALLOWED_ACTION.md").read_text(encoding="utf-8")
            log = json.loads((api_context / "API_DECISION_LOG.json").read_text(encoding="utf-8"))
            self.assertEqual(result["gate_decision"]["next_allowed_action"], "retry_current_round")
            self.assertTrue(result["gate_decision"]["api_decision_applied"])
            self.assertEqual(result["queue_final_status"], "blocked")
            self.assertEqual(queue_after["rounds"][0]["status"], "blocked")
            self.assertIn("retry_current_round", next_action)
            self.assertEqual(log["latest"]["decision"], "retry")
            self.assertEqual(log["latest"]["applied_action"], "retry_current_round")

    def test_execute_gate_verification_failed_marks_failed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = write_package(root / "packages", "ROUND-A")
            task_dir = root / "execution_engine" / "ROUND-A"
            task_dir.mkdir(parents=True)
            (task_dir / "API_RESPONSE.md").write_text("Completed.", encoding="utf-8")
            write_json(task_dir / "execution_engine_result.json", {"status": "action_applied"})
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            verification = root / "verification"
            observer = root / "observer"
            write_json(queue, {"rounds": [{"id": "ROUND-A", "status": "ready", "path": str(package), "depends_on": []}]})
            write_json(verification / "VERIFICATION_RESULT.json", {"status": "failed"})
            write_json(observer / "LATEST_FILE_CHANGES.json", {"forbidden_changes": []})

            with patch("scripts.round_queue_runner.subprocess.run") as mocked_run:
                mocked_run.return_value.returncode = 0
                mocked_run.return_value.stdout = "ok"
                mocked_run.return_value.stderr = ""
                result = run_once(
                    queue_path=queue,
                    iteration_dir=iteration,
                    results_root=root / "results",
                    execution_root=root / "execution_engine",
                    verification_dir=verification,
                    observer_dir=observer,
                    mode="execute",
                )
            queue_after = json.loads(queue.read_text(encoding="utf-8"))

            self.assertEqual(result["queue_final_status"], "failed")
            self.assertEqual(queue_after["rounds"][0]["status"], "failed")

    def test_execute_gate_failure_ignores_api_continue_decision(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = write_package(root / "packages", "ROUND-A")
            task_dir = root / "execution_engine" / "ROUND-A"
            task_dir.mkdir(parents=True)
            (task_dir / "API_RESPONSE.md").write_text("Completed.", encoding="utf-8")
            write_json(task_dir / "execution_engine_result.json", {"status": "action_applied"})
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            verification = root / "verification"
            observer = root / "observer"
            api_context = root / "api_context"
            write_json(queue, {"rounds": [{"id": "ROUND-A", "status": "ready", "path": str(package), "depends_on": []}]})
            write_json(verification / "VERIFICATION_RESULT.json", {"status": "failed"})
            write_json(observer / "LATEST_FILE_CHANGES.json", {"forbidden_changes": []})
            write_json(
                api_context / "API_JUDGMENT_RESULT.json",
                {
                    "decision": "continue",
                    "confidence": 0.95,
                    "risk_level": "low",
                    "recommended_next_action": "start_next_ready_round",
                },
            )

            with patch("scripts.round_queue_runner.subprocess.run") as mocked_run:
                mocked_run.return_value.returncode = 0
                mocked_run.return_value.stdout = "ok"
                mocked_run.return_value.stderr = ""
                result = run_once(
                    queue_path=queue,
                    iteration_dir=iteration,
                    results_root=root / "results",
                    execution_root=root / "execution_engine",
                    verification_dir=verification,
                    observer_dir=observer,
                    api_context_dir=api_context,
                    mode="execute",
                )

            queue_after = json.loads(queue.read_text(encoding="utf-8"))
            log = json.loads((api_context / "API_DECISION_LOG.json").read_text(encoding="utf-8"))
            self.assertEqual(result["gate_decision"]["next_allowed_action"], "stop_due_to_failure")
            self.assertFalse(result["gate_decision"]["api_decision_applied"])
            self.assertEqual(queue_after["rounds"][0]["status"], "failed")
            self.assertEqual(log["latest"]["decision"], "continue")
            self.assertEqual(log["latest"]["applied_action"], "stop_due_to_failure")

    def test_execute_gate_forbidden_change_marks_failed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = write_package(root / "packages", "ROUND-A")
            task_dir = root / "execution_engine" / "ROUND-A"
            task_dir.mkdir(parents=True)
            (task_dir / "API_RESPONSE.md").write_text("Completed.", encoding="utf-8")
            write_json(task_dir / "execution_engine_result.json", {"status": "action_applied"})
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            verification = root / "verification"
            observer = root / "observer"
            write_json(queue, {"rounds": [{"id": "ROUND-A", "status": "ready", "path": str(package), "depends_on": []}]})
            write_json(verification / "VERIFICATION_RESULT.json", {"status": "passed"})
            write_json(observer / "LATEST_FILE_CHANGES.json", {"forbidden_changes": ["scripts/local_action_runner.py"]})

            with patch("scripts.round_queue_runner.subprocess.run") as mocked_run:
                mocked_run.return_value.returncode = 0
                mocked_run.return_value.stdout = "ok"
                mocked_run.return_value.stderr = ""
                result = run_once(
                    queue_path=queue,
                    iteration_dir=iteration,
                    results_root=root / "results",
                    execution_root=root / "execution_engine",
                    verification_dir=verification,
                    observer_dir=observer,
                    mode="execute",
                )
            queue_after = json.loads(queue.read_text(encoding="utf-8"))

            self.assertEqual(result["queue_final_status"], "failed")
            self.assertEqual(queue_after["rounds"][0]["status"], "failed")

    def test_execute_local_safe_creates_marker_and_accepts_round(self) -> None:
        target = ROOT / "runtime" / "test_creation" / "unit_local_safe_marker.txt"

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = write_package(root / "packages", "ROUND-LOCAL")
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            verification = root / "verification"
            observer = root / "observer"
            write_json(
                queue,
                {
                    "rounds": [
                        {
                            "id": "ROUND-LOCAL",
                            "status": "ready",
                            "path": str(package),
                            "depends_on": [],
                            "task_id": "TASK-LOCAL-MARKER",
                            "execution_mode": "local_safe",
                            "local_safe_target": "runtime/test_creation/unit_local_safe_marker.txt",
                            "local_safe_content": "ROUND-SYS-005 local safe unit test passed",
                        }
                    ]
                },
            )

            result = run_once(
                queue_path=queue,
                iteration_dir=iteration,
                results_root=root / "results",
                execution_root=root / "execution_engine",
                verification_dir=verification,
                observer_dir=observer,
                mode="execute",
            )

            queue_after = json.loads(queue.read_text(encoding="utf-8"))
            verification_result = json.loads((verification / "VERIFICATION_RESULT.json").read_text(encoding="utf-8"))

            self.assertTrue(target.exists())
            self.assertEqual(target.read_text(encoding="utf-8").strip(), "ROUND-SYS-005 local safe unit test passed")
            self.assertEqual(result["execution_result"]["status"], "local_safe_completed")
            self.assertIn("scripts\\local_safe_executor.py", " ".join(result["execution_result"]["command"]))
            self.assertEqual(result["collected_result"]["status"], "collected")
            self.assertEqual(result["queue_final_status"], "accepted")
            self.assertEqual(queue_after["rounds"][0]["status"], "accepted")
            self.assertEqual(verification_result["status"], "passed")
            self.assertTrue(verification_result["checks"]["result_files_changed_ok"])

    def test_prepare_only_local_safe_does_not_create_marker(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            marker_name = f"prepare_only_{root.name}.txt"
            target = ROOT / "runtime" / "test_creation" / marker_name
            package = write_package(root / "packages", "ROUND-LOCAL-PREPARE")
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            write_json(
                queue,
                {
                    "rounds": [
                        {
                            "id": "ROUND-LOCAL-PREPARE",
                            "status": "ready",
                            "path": str(package),
                            "depends_on": [],
                            "task_id": "TASK-LOCAL-PREPARE",
                            "execution_mode": "local_safe",
                            "local_safe_target": f"runtime/test_creation/{marker_name}",
                        }
                    ]
                },
            )

            result = run_once(
                queue_path=queue,
                iteration_dir=iteration,
                results_root=root / "results",
                execution_root=root / "execution_engine",
                verification_dir=root / "verification",
                observer_dir=root / "observer",
                mode="prepare_only",
            )

            self.assertEqual(result["execution_result"]["status"], "prepare_only")
            self.assertFalse(target.exists())

    def test_execute_dry_run_local_safe_does_not_create_marker(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            marker_name = f"dry_run_{root.name}.txt"
            target = ROOT / "runtime" / "test_creation" / marker_name
            package = write_package(root / "packages", "ROUND-LOCAL-DRY")
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            write_json(
                queue,
                {
                    "rounds": [
                        {
                            "id": "ROUND-LOCAL-DRY",
                            "status": "ready",
                            "path": str(package),
                            "depends_on": [],
                            "task_id": "TASK-LOCAL-DRY",
                            "execution_mode": "local_safe",
                            "local_safe_target": f"runtime/test_creation/{marker_name}",
                        }
                    ]
                },
            )

            result = run_once(
                queue_path=queue,
                iteration_dir=iteration,
                results_root=root / "results",
                execution_root=root / "execution_engine",
                verification_dir=root / "verification",
                observer_dir=root / "observer",
                mode="execute",
                dry_run=True,
            )

            request = json.loads((iteration / "EXECUTION_REQUEST.json").read_text(encoding="utf-8"))
            self.assertEqual(result["execution_result"]["status"], "dry_run")
            self.assertEqual(result["execution_result"]["execution_mode"], "local_safe")
            self.assertTrue(request["dry_run"])
            self.assertFalse(target.exists())

    def test_local_safe_can_be_marked_by_package_status(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            marker_name = f"status_local_safe_{root.name}.txt"
            target = ROOT / "runtime" / "test_creation" / marker_name
            package = write_package(root / "packages", "ROUND-LOCAL-STATUS")
            write_json(
                package / "STATUS.json",
                {
                    "round_id": "ROUND-LOCAL-STATUS",
                    "execution_mode": "local_safe",
                    "local_safe_target": f"runtime/test_creation/{marker_name}",
                    "local_safe_content": "ROUND-SYS-005 status local safe passed",
                },
            )
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            write_json(
                queue,
                {
                    "rounds": [
                        {
                            "id": "ROUND-LOCAL-STATUS",
                            "status": "ready",
                            "path": str(package),
                            "depends_on": [],
                            "task_id": "TASK-LOCAL-STATUS",
                        }
                    ]
                },
            )

            result = run_once(
                queue_path=queue,
                iteration_dir=iteration,
                results_root=root / "results",
                execution_root=root / "execution_engine",
                verification_dir=root / "verification",
                observer_dir=root / "observer",
                mode="execute",
            )

            self.assertTrue(target.exists())
            self.assertEqual(target.read_text(encoding="utf-8").strip(), "ROUND-SYS-005 status local safe passed")
            self.assertEqual(result["execution_result"]["status"], "local_safe_completed")
            self.assertEqual(result["queue_final_status"], "accepted")

    def test_local_safe_can_be_marked_by_task_list(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            marker_name = f"task_list_local_safe_{root.name}.txt"
            target = ROOT / "runtime" / "test_creation" / marker_name
            package = write_package(root / "packages", "ROUND-LOCAL-TASK-LIST")
            (package / "TASK_LIST.md").write_text(
                "- TASK-LOCAL-TASK-LIST\n- execution_mode: local_safe\n",
                encoding="utf-8",
            )
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            write_json(
                queue,
                {
                    "rounds": [
                        {
                            "id": "ROUND-LOCAL-TASK-LIST",
                            "status": "ready",
                            "path": str(package),
                            "depends_on": [],
                            "task_id": "TASK-LOCAL-TASK-LIST",
                            "local_safe_target": f"runtime/test_creation/{marker_name}",
                            "local_safe_content": "ROUND-SYS-005 task list local safe passed",
                        }
                    ]
                },
            )

            result = run_once(
                queue_path=queue,
                iteration_dir=iteration,
                results_root=root / "results",
                execution_root=root / "execution_engine",
                verification_dir=root / "verification",
                observer_dir=root / "observer",
                mode="execute",
            )

            self.assertTrue(target.exists())
            self.assertEqual(target.read_text(encoding="utf-8").strip(), "ROUND-SYS-005 task list local safe passed")
            self.assertEqual(result["execution_result"]["status"], "local_safe_completed")
            self.assertEqual(result["queue_final_status"], "accepted")

    def test_local_safe_execution_failure_is_not_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = write_package(root / "packages", "ROUND-LOCAL-FAIL")
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            write_json(
                queue,
                {
                    "rounds": [
                        {
                            "id": "ROUND-LOCAL-FAIL",
                            "status": "ready",
                            "path": str(package),
                            "depends_on": [],
                            "task_id": "TASK-LOCAL-FAIL",
                            "execution_mode": "local_safe",
                            "local_safe_target": "scripts/evil.py",
                        }
                    ]
                },
            )

            result = run_once(
                queue_path=queue,
                iteration_dir=iteration,
                results_root=root / "results",
                execution_root=root / "execution_engine",
                verification_dir=root / "verification",
                observer_dir=root / "observer",
                mode="execute",
            )
            queue_after = json.loads(queue.read_text(encoding="utf-8"))

            self.assertEqual(result["execution_result"]["status"], "local_safe_failed")
            self.assertEqual(result["queue_final_status"], "blocked")
            self.assertEqual(queue_after["rounds"][0]["status"], "blocked")
            self.assertFalse((ROOT / "scripts" / "evil.py").exists())

    def test_prepare_only_local_action_does_not_execute_action(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target_name = f"prepare_only_local_action_{root.name}.txt"
            target = ROOT / "runtime" / "test_creation" / target_name
            if target.exists():
                target.unlink()
            package = write_package(root / "packages", "ROUND-LOCAL-ACTION-PREPARE")
            write_action_package(package, target_name)
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            write_json(
                queue,
                {
                    "rounds": [
                        {
                            "id": "ROUND-LOCAL-ACTION-PREPARE",
                            "status": "ready",
                            "path": str(package),
                            "depends_on": [],
                            "task_id": "TASK-LOCAL-ACTION",
                            "execution_mode": "local_action",
                        }
                    ]
                },
            )

            result = run_once(
                queue_path=queue,
                iteration_dir=iteration,
                results_root=root / "results",
                execution_root=root / "execution_engine",
                verification_dir=root / "verification",
                observer_dir=root / "observer",
                mode="prepare_only",
            )
            request = json.loads((iteration / "EXECUTION_REQUEST.json").read_text(encoding="utf-8"))

            self.assertEqual(result["execution_result"]["status"], "prepare_only")
            self.assertEqual(request["execution_mode"], "local_action")
            self.assertIn("ACTION_PACKAGE.json", request["action_package_path"])
            self.assertFalse(target.exists())

    def test_execute_dry_run_local_action_does_not_execute_action(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target_name = f"dry_run_local_action_{root.name}.txt"
            target = ROOT / "runtime" / "test_creation" / target_name
            if target.exists():
                target.unlink()
            package = write_package(root / "packages", "ROUND-LOCAL-ACTION-DRY")
            write_action_package(package, target_name)
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            write_json(
                queue,
                {
                    "rounds": [
                        {
                            "id": "ROUND-LOCAL-ACTION-DRY",
                            "status": "ready",
                            "path": str(package),
                            "depends_on": [],
                            "task_id": "TASK-LOCAL-ACTION",
                            "execution_mode": "local_action",
                        }
                    ]
                },
            )

            result = run_once(
                queue_path=queue,
                iteration_dir=iteration,
                results_root=root / "results",
                execution_root=root / "execution_engine",
                verification_dir=root / "verification",
                observer_dir=root / "observer",
                mode="execute",
                dry_run=True,
            )

            self.assertEqual(result["execution_result"]["status"], "dry_run")
            self.assertEqual(result["execution_result"]["execution_mode"], "local_action")
            self.assertIn("scripts\\local_action_executor.py", " ".join(result["execution_result"]["command"]))
            self.assertFalse(target.exists())

    def test_execute_local_action_calls_executor_collects_and_accepts_round(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target_name = f"execute_local_action_{root.name}.txt"
            target = ROOT / "runtime" / "test_creation" / target_name
            if target.exists():
                target.unlink()
            package = write_package(root / "packages", "ROUND-LOCAL-ACTION")
            write_action_package(package, target_name)
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            verification = root / "verification"
            observer = root / "observer"
            write_json(
                queue,
                {
                    "rounds": [
                        {
                            "id": "ROUND-LOCAL-ACTION",
                            "status": "ready",
                            "path": str(package),
                            "depends_on": [],
                            "task_id": "TASK-LOCAL-ACTION",
                            "execution_mode": "local_action",
                        }
                    ]
                },
            )

            result = run_once(
                queue_path=queue,
                iteration_dir=iteration,
                results_root=root / "results",
                execution_root=root / "execution_engine",
                verification_dir=verification,
                observer_dir=observer,
                mode="execute",
            )
            queue_after = json.loads(queue.read_text(encoding="utf-8"))
            verification_result = json.loads((verification / "VERIFICATION_RESULT.json").read_text(encoding="utf-8"))

            self.assertTrue(target.exists())
            self.assertEqual(target.read_text(encoding="utf-8"), "ROUND-SYS-006 local action runner integration passed")
            self.assertEqual(result["execution_result"]["status"], "local_action_completed")
            self.assertIn("scripts\\local_action_executor.py", " ".join(result["execution_result"]["command"]))
            self.assertEqual(result["collected_result"]["status"], "collected")
            self.assertEqual(result["queue_final_status"], "accepted")
            self.assertEqual(result["round_summary_result"]["status"], "summary_generated")
            self.assertEqual(queue_after["rounds"][0]["status"], "accepted")
            self.assertEqual(verification_result["status"], "passed")
            self.assertTrue(verification_result["checks"]["registry_validation_passed"])
            self.assertTrue((root / "results" / "ROUND-LOCAL-ACTION" / "ROUND_SUMMARY.md").exists())
            self.assertEqual(result["project_control_result"]["status"], "project_control_refreshed")
            self.assertTrue((root / "project_state" / "PROJECT_PROGRESS.json").exists())
            self.assertTrue((root / "project_state" / "PROJECT_BLUEPRINT_STATUS.md").exists())
            self.assertTrue((root / "project_state" / "ROUND_STRATEGY.json").exists())

    def test_execute_with_auto_goal_registers_next_round_after_acceptance(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target_name = f"auto_goal_local_action_{root.name}.txt"
            target = ROOT / "runtime" / "test_creation" / target_name
            if target.exists():
                target.unlink()
            package = write_package(root / "workbench_execution_queue", "ROUND-LOCAL-ACTION")
            write_action_package(package, target_name)
            queue = root / "workbench_execution_queue" / "queue.json"
            iteration = root / "runtime" / "iteration_loop"
            verification = root / "runtime" / "verification"
            observer = root / "runtime" / "observer"
            write_json(
                queue,
                {
                    "rounds": [
                        {
                            "id": "ROUND-LOCAL-ACTION",
                            "status": "ready",
                            "path": str(package),
                            "depends_on": [],
                            "task_id": "TASK-LOCAL-ACTION",
                            "execution_mode": "local_action",
                        }
                    ]
                },
            )

            result = run_once(
                queue_path=queue,
                iteration_dir=iteration,
                results_root=root / "runtime" / "results",
                execution_root=root / "runtime" / "execution_engine",
                verification_dir=verification,
                observer_dir=observer,
                mode="execute",
                auto_goal=True,
            )
            queue_after = json.loads(queue.read_text(encoding="utf-8"))
            next_goal = root / "runtime" / "goal_state" / "NEXT_GOAL.md"
            current_phase = root / "runtime" / "project_state" / "CURRENT_PHASE.json"
            round_strategy = root / "runtime" / "project_state" / "ROUND_STRATEGY.json"

            self.assertEqual(result["queue_final_status"], "accepted")
            self.assertEqual(result["auto_goal_result"]["status"], "round_generated")
            self.assertEqual(result["auto_goal_result"]["phase_detection"]["phase"], "execution")
            self.assertEqual(result["auto_goal_result"]["strategy"]["strategy"], "expansion")
            self.assertTrue(next_goal.exists())
            self.assertTrue(current_phase.exists())
            self.assertTrue(round_strategy.exists())
            self.assertTrue((root / "runtime" / "project_state" / "PROJECT_PROGRESS.json").exists())
            self.assertTrue((root / "runtime" / "project_state" / "PROJECT_BLUEPRINT_STATUS.md").exists())
            self.assertIn("GOAL-AUTO-002", next_goal.read_text(encoding="utf-8"))
            self.assertEqual(queue_after["rounds"][0]["status"], "accepted")
            self.assertEqual(queue_after["rounds"][1]["id"], "ROUND-AUTO-002")
            self.assertEqual(queue_after["rounds"][1]["status"], "ready")

    def test_auto_loop_records_project_control_after_round_summary(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target_name = f"project_control_auto_loop_{root.name}.txt"
            target = ROOT / "runtime" / "test_creation" / target_name
            if target.exists():
                target.unlink()
            package = write_package(root / "workbench_execution_queue", "ROUND-LOCAL-ACTION")
            write_action_package(package, target_name)
            queue = root / "workbench_execution_queue" / "queue.json"
            write_json(
                queue,
                {
                    "rounds": [
                        {
                            "id": "ROUND-LOCAL-ACTION",
                            "status": "ready",
                            "path": str(package),
                            "depends_on": [],
                            "task_id": "TASK-LOCAL-ACTION",
                            "execution_mode": "local_action",
                        }
                    ]
                },
            )

            result = run_auto_loop(
                max_rounds=1,
                queue_path=queue,
                iteration_dir=root / "runtime" / "iteration_loop",
                results_root=root / "runtime" / "results",
                execution_root=root / "runtime" / "execution_engine",
                verification_dir=root / "runtime" / "verification",
                observer_dir=root / "runtime" / "observer",
                mode="execute",
            )
            project_entries = [item for item in result["history"] if item.get("phase") == "project_control"]
            strategy = json.loads((root / "runtime" / "project_state" / "ROUND_STRATEGY.json").read_text(encoding="utf-8"))

            self.assertEqual(result["status"], "completed")
            self.assertTrue(project_entries)
            self.assertEqual(project_entries[0]["status"], "project_control_refreshed")
            self.assertTrue((root / "runtime" / "project_state" / "PROJECT_PROGRESS.json").exists())
            self.assertTrue((root / "runtime" / "project_state" / "PROJECT_BLUEPRINT_STATUS.md").exists())
            self.assertIn("progress_snapshot", strategy)

    def test_auto_goal_chain_passes_strategy_to_round_generator(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            queue = root / "workbench_execution_queue" / "queue.json"
            results = root / "runtime" / "results"
            existing_target = ROOT / "runtime" / "test_creation" / f"strategy_pass_{root.name}.txt"
            existing_target.parent.mkdir(parents=True, exist_ok=True)
            existing_target.write_text("base", encoding="utf-8")
            relative_target = str(existing_target.relative_to(ROOT))
            rounds = []
            for number in range(1, 6):
                round_id = f"ROUND-AUTO-{number:03d}"
                rounds.append({"id": round_id, "round_id": round_id, "status": "accepted", "depends_on": []})
                summary_dir = results / round_id
                summary_dir.mkdir(parents=True, exist_ok=True)
                (summary_dir / "ROUND_SUMMARY.md").write_text(f"# {round_id}\n\naccepted", encoding="utf-8")
            write_json(results / "ROUND-AUTO-005" / "RESULT.json", {"files_changed": [relative_target]})
            write_json(queue, {"rounds": rounds})

            result = run_auto_goal_chain(
                queue_path=queue,
                goal_state_dir=root / "runtime" / "goal_state",
                project_state_dir=root / "runtime" / "project_state",
                queue_root=root / "workbench_execution_queue",
                results_root=results,
            )
            action_package = json.loads(
                (root / "workbench_execution_queue" / "ROUND-AUTO-006" / "ACTION_PACKAGE.json").read_text(encoding="utf-8")
            )

            self.assertTrue(result["passed"], result)
            self.assertEqual(result["strategy"]["strategy"], "polish")
            self.assertEqual(result["blueprint_status"]["next_recommendation"]["decision"], "polish")
            self.assertEqual(result["goal_generation"]["blueprint"]["next_recommendation"], "polish")
            self.assertEqual(result["goal_generation"]["generated_goal"]["expected_action_type"], "append_file")
            self.assertEqual(result["round_generation"]["strategy"], "polish")
            self.assertEqual(result["round_generation"]["action_type"], "append_file")
            self.assertEqual(action_package["actions"][0]["action_type"], "append_file")
            self.assertTrue(action_package["actions"][0]["target_path"].startswith("runtime/test_creation/"))

    def test_local_action_failure_is_not_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = write_package(root / "packages", "ROUND-LOCAL-ACTION-FAIL")
            write_json(
                package / "ACTION_PACKAGE.json",
                {
                    "round_id": "ROUND-LOCAL-ACTION-FAIL",
                    "task_id": "TASK-LOCAL-ACTION-FAIL",
                    "execution_mode": "local_action",
                    "actions": [
                        {
                            "action_id": "ACTION-001",
                            "action_type": "write_file",
                            "target_path": "scripts/evil.py",
                            "content": "bad",
                        }
                    ],
                },
            )
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            verification = root / "verification"
            write_json(
                queue,
                {
                    "rounds": [
                        {
                            "id": "ROUND-LOCAL-ACTION-FAIL",
                            "status": "ready",
                            "path": str(package),
                            "depends_on": [],
                            "task_id": "TASK-LOCAL-ACTION-FAIL",
                            "execution_mode": "local_action",
                        }
                    ]
                },
            )
            write_json(verification / "VERIFICATION_RESULT.json", {"status": "passed"})

            result = run_once(
                queue_path=queue,
                iteration_dir=iteration,
                results_root=root / "results",
                execution_root=root / "execution_engine",
                verification_dir=verification,
                observer_dir=root / "observer",
                mode="execute",
            )
            queue_after = json.loads(queue.read_text(encoding="utf-8"))

            self.assertEqual(result["execution_result"]["status"], "local_action_failed")
            self.assertEqual(result["queue_final_status"], "blocked")
            self.assertEqual(queue_after["rounds"][0]["status"], "blocked")
            self.assertFalse((ROOT / "scripts" / "evil.py").exists())

    def test_local_action_can_be_marked_by_status_and_task_list(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target_name = f"task_list_local_action_{root.name}.txt"
            target = ROOT / "runtime" / "test_creation" / target_name
            if target.exists():
                target.unlink()
            package = write_package(root / "packages", "ROUND-LOCAL-ACTION-TASK-LIST")
            (package / "TASK_LIST.md").write_text(
                "- TASK-LOCAL-ACTION-TASK-LIST\n- execution_mode: local_action\n",
                encoding="utf-8",
            )
            write_json(package / "STATUS.json", {"execution_mode": "local_action"})
            write_action_package(package, target_name, task_id="TASK-LOCAL-ACTION-TASK-LIST")
            command = build_local_action_command(
                {"id": "ROUND-LOCAL-ACTION-TASK-LIST", "path": str(package), "task_id": "TASK-LOCAL-ACTION-TASK-LIST"},
                execution_root=root / "execution_engine",
                observer_dir=root / "observer",
            )

            self.assertIn("scripts\\local_action_executor.py", " ".join(command))
            self.assertIn("ACTION_PACKAGE.json", " ".join(command))

    def test_dependency_not_satisfied_is_not_ready(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            write_json(
                queue,
                {
                    "rounds": [
                        {"id": "ROUND-A", "status": "ready", "depends_on": ["ROUND-Z"]}
                    ]
                },
            )

            result = run_once(queue_path=queue, iteration_dir=iteration, results_root=root / "results")
            queue_after = json.loads(queue.read_text(encoding="utf-8"))

            self.assertEqual(result["status"], "idle")
            self.assertEqual(queue_after["rounds"][0]["status"], "ready")
            self.assertFalse((iteration / "CURRENT_ROUND.json").exists())

    def test_first_round_accepted_unlocks_second_round(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package_a = write_package(root / "packages", "ROUND-A")
            package_b = write_package(root / "packages", "ROUND-B")
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            verification = root / "verification"
            observer = root / "observer"
            write_json(
                queue,
                {
                    "rounds": [
                        {"id": "ROUND-A", "status": "ready", "path": str(package_a), "depends_on": []},
                        {"id": "ROUND-B", "status": "blocked", "path": str(package_b), "depends_on": ["ROUND-A"]},
                    ]
                },
            )
            write_json(root / "results" / "ROUND-A" / "RESULT.json", {"round_id": "ROUND-A", "declared_completion": True})
            write_json(verification / "VERIFICATION_RESULT.json", {"status": "passed"})
            write_json(observer / "LATEST_FILE_CHANGES.json", {"forbidden_changes": []})

            result = run_auto_advance(
                max_rounds=1,
                queue_path=queue,
                iteration_dir=iteration,
                results_root=root / "results",
                verification_dir=verification,
                observer_dir=observer,
            )
            queue_after = json.loads(queue.read_text(encoding="utf-8"))

            self.assertEqual(result["rounds_run"], 1)
            self.assertEqual(queue_after["rounds"][0]["status"], "accepted")
            self.assertEqual(queue_after["rounds"][1]["status"], "ready")
            self.assertTrue((iteration / "AUTO_ADVANCE_RESULT.md").exists())

    def test_second_round_failure_stops_before_third(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package_a = write_package(root / "packages", "ROUND-A")
            package_b = write_package(root / "packages", "ROUND-B")
            package_c = write_package(root / "packages", "ROUND-C")
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            verification = root / "verification"
            observer = root / "observer"
            write_json(
                queue,
                {
                    "rounds": [
                        {"id": "ROUND-A", "status": "accepted", "path": str(package_a), "depends_on": []},
                        {"id": "ROUND-B", "status": "ready", "path": str(package_b), "depends_on": ["ROUND-A"]},
                        {"id": "ROUND-C", "status": "blocked", "path": str(package_c), "depends_on": ["ROUND-B"]},
                    ]
                },
            )
            write_json(root / "results" / "ROUND-B" / "RESULT.json", {"round_id": "ROUND-B", "declared_completion": True})
            write_json(verification / "VERIFICATION_RESULT.json", {"status": "failed"})
            write_json(observer / "LATEST_FILE_CHANGES.json", {"forbidden_changes": []})

            result = run_auto_advance(
                max_rounds=3,
                queue_path=queue,
                iteration_dir=iteration,
                results_root=root / "results",
                verification_dir=verification,
                observer_dir=observer,
            )
            queue_after = json.loads(queue.read_text(encoding="utf-8"))

            self.assertEqual(result["rounds_run"], 0)
            self.assertEqual(result["stop_reason"], "stop_due_to_failure")
            self.assertEqual(queue_after["rounds"][1]["status"], "failed")
            self.assertEqual(queue_after["rounds"][2]["status"], "blocked")

    def test_max_rounds_limit_is_respected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package_a = write_package(root / "packages", "ROUND-A")
            package_b = write_package(root / "packages", "ROUND-B")
            queue = root / "queue.json"
            iteration = root / "iteration_loop"
            verification = root / "verification"
            observer = root / "observer"
            write_json(
                queue,
                {
                    "rounds": [
                        {"id": "ROUND-A", "status": "ready", "path": str(package_a), "depends_on": []},
                        {"id": "ROUND-B", "status": "blocked", "path": str(package_b), "depends_on": ["ROUND-A"]},
                    ]
                },
            )
            write_json(root / "results" / "ROUND-A" / "RESULT.json", {"round_id": "ROUND-A", "declared_completion": True})
            write_json(root / "results" / "ROUND-B" / "RESULT.json", {"round_id": "ROUND-B", "declared_completion": True})
            write_json(verification / "VERIFICATION_RESULT.json", {"status": "passed"})
            write_json(observer / "LATEST_FILE_CHANGES.json", {"forbidden_changes": []})

            result = run_auto_advance(
                max_rounds=1,
                queue_path=queue,
                iteration_dir=iteration,
                results_root=root / "results",
                verification_dir=verification,
                observer_dir=observer,
            )
            queue_after = json.loads(queue.read_text(encoding="utf-8"))

            self.assertEqual(result["status"], "completed")
            self.assertEqual(result["rounds_run"], 1)
            self.assertEqual(result["stop_reason"], "max_rounds_reached")
            self.assertEqual(queue_after["rounds"][0]["status"], "accepted")
            self.assertEqual(queue_after["rounds"][1]["status"], "ready")

    def test_auto_advance_with_auto_goal_can_execute_generated_next_round(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target_name = f"auto_loop_local_action_{root.name}.txt"
            target = ROOT / "runtime" / "test_creation" / target_name
            if target.exists():
                target.unlink()
            package = write_package(root / "workbench_execution_queue", "ROUND-LOCAL-ACTION")
            write_action_package(package, target_name)
            queue = root / "workbench_execution_queue" / "queue.json"
            iteration = root / "runtime" / "iteration_loop"
            verification = root / "runtime" / "verification"
            observer = root / "runtime" / "observer"
            write_json(
                queue,
                {
                    "rounds": [
                        {
                            "id": "ROUND-LOCAL-ACTION",
                            "status": "ready",
                            "path": str(package),
                            "depends_on": [],
                            "task_id": "TASK-LOCAL-ACTION",
                            "execution_mode": "local_action",
                        }
                    ]
                },
            )

            result = run_auto_advance(
                max_rounds=2,
                queue_path=queue,
                iteration_dir=iteration,
                results_root=root / "runtime" / "results",
                execution_root=root / "runtime" / "execution_engine",
                verification_dir=verification,
                observer_dir=observer,
                mode="execute",
                auto_goal=True,
            )
            queue_after = json.loads(queue.read_text(encoding="utf-8"))

            self.assertEqual(result["status"], "completed")
            self.assertEqual(result["rounds_run"], 2)
            self.assertEqual(queue_after["rounds"][0]["status"], "accepted")
            self.assertEqual(queue_after["rounds"][1]["id"], "ROUND-AUTO-002")
            self.assertEqual(queue_after["rounds"][1]["status"], "accepted")
            self.assertEqual(queue_after["rounds"][2]["id"], "ROUND-AUTO-003")
            self.assertEqual(queue_after["rounds"][2]["status"], "ready")
            self.assertTrue((ROOT / "runtime" / "test_creation" / "round_auto_002_marker.txt").exists())
            auto_goal_entries = [item for item in result["history"] if item.get("phase") == "auto_goal"]
            self.assertEqual(len(auto_goal_entries), 2)
            self.assertEqual({item["strategy"]["strategy"] for item in auto_goal_entries}, {"expansion"})

    def test_auto_loop_can_shift_from_expansion_to_polish_action(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            queue_root = root / "workbench_execution_queue"
            results = root / "runtime" / "results"
            package = write_package(queue_root, "ROUND-AUTO-005")
            target_name = f"strategy_shift_{root.name}.txt"
            write_action_package(package, target_name, task_id="TASK-AUTO-005-LOCAL-ACTION")
            for number in range(1, 3):
                summary_dir = results / f"ROUND-AUTO-{number:03d}"
                summary_dir.mkdir(parents=True, exist_ok=True)
                (summary_dir / "ROUND_SUMMARY.md").write_text("accepted", encoding="utf-8")
            write_json(
                queue_root / "queue.json",
                {
                    "rounds": [
                        {"id": f"ROUND-AUTO-{number:03d}", "round_id": f"ROUND-AUTO-{number:03d}", "status": "accepted", "depends_on": []}
                        for number in range(1, 5)
                    ]
                    + [
                        {
                            "id": "ROUND-AUTO-005",
                            "round_id": "ROUND-AUTO-005",
                            "status": "ready",
                            "path": str(package),
                            "depends_on": [],
                            "task_id": "TASK-AUTO-005-LOCAL-ACTION",
                            "execution_mode": "local_action",
                        }
                    ]
                },
            )

            result = run_auto_loop(
                max_rounds=2,
                queue_path=queue_root / "queue.json",
                iteration_dir=root / "runtime" / "iteration_loop",
                results_root=results,
                execution_root=root / "runtime" / "execution_engine",
                verification_dir=root / "runtime" / "verification",
                observer_dir=root / "runtime" / "observer",
                mode="execute",
            )
            queue_after = json.loads((queue_root / "queue.json").read_text(encoding="utf-8"))
            round_005_action = json.loads((queue_root / "ROUND-AUTO-005" / "ACTION_PACKAGE.json").read_text(encoding="utf-8"))["actions"][0]
            round_006_action = json.loads((queue_root / "ROUND-AUTO-006" / "ACTION_PACKAGE.json").read_text(encoding="utf-8"))["actions"][0]

            self.assertEqual(result["status"], "completed")
            self.assertEqual(result["rounds_run"], 2)
            self.assertEqual(queue_after["rounds"][4]["status"], "accepted")
            self.assertEqual(queue_after["rounds"][5]["id"], "ROUND-AUTO-006")
            self.assertEqual(queue_after["rounds"][5]["status"], "accepted")
            self.assertEqual(round_005_action["action_type"], "write_file")
            self.assertEqual(round_006_action["action_type"], "append_file")
            self.assertEqual(round_006_action["target_path"], f"runtime/test_creation/{target_name}")

    def test_auto_loop_defaults_to_bounded_five_rounds(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target_name = f"auto_loop_default_{root.name}.txt"
            target = ROOT / "runtime" / "test_creation" / target_name
            if target.exists():
                target.unlink()
            package = write_package(root / "workbench_execution_queue", "ROUND-LOCAL-ACTION")
            write_action_package(package, target_name)
            queue = root / "workbench_execution_queue" / "queue.json"
            write_json(
                queue,
                {
                    "rounds": [
                        {
                            "id": "ROUND-LOCAL-ACTION",
                            "status": "ready",
                            "path": str(package),
                            "depends_on": [],
                            "task_id": "TASK-LOCAL-ACTION",
                            "execution_mode": "local_action",
                        }
                    ]
                },
            )

            result = run_auto_loop(
                queue_path=queue,
                iteration_dir=root / "runtime" / "iteration_loop",
                results_root=root / "runtime" / "results",
                execution_root=root / "runtime" / "execution_engine",
                verification_dir=root / "runtime" / "verification",
                observer_dir=root / "runtime" / "observer",
            )
            queue_after = json.loads(queue.read_text(encoding="utf-8"))

            self.assertEqual(DEFAULT_AUTO_LOOP_MAX_ROUNDS, 5)
            self.assertEqual(result["status"], "completed")
            self.assertEqual(result["rounds_run"], 5)
            self.assertEqual(result["max_rounds"], 5)
            self.assertEqual(queue_after["rounds"][0]["status"], "accepted")
            self.assertEqual(queue_after["rounds"][1]["id"], "ROUND-AUTO-002")
            self.assertEqual(queue_after["rounds"][1]["status"], "accepted")
            self.assertEqual(queue_after["rounds"][2]["id"], "ROUND-AUTO-003")
            self.assertEqual(queue_after["rounds"][2]["status"], "accepted")
            auto_goal_entries = [item for item in result["history"] if item.get("phase") == "auto_goal"]
            self.assertEqual(len(auto_goal_entries), 5)
            strategies = {item["strategy"]["next_round_type"] for item in auto_goal_entries}
            self.assertIn("EXPANSION_ROUND", strategies)
            self.assertIn("POLISH_ROUND", strategies)

    def test_auto_loop_accepts_api_context_dir_from_cli_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            queue_root = root / "workbench_execution_queue"
            results = root / "runtime" / "results"
            package = write_package(queue_root, "ROUND-LOCAL-ACTION")
            target_name = f"auto_loop_api_context_{root.name}.txt"
            write_json(
                package / "ACTION_PACKAGE.json",
                {
                    "round_id": "ROUND-LOCAL-ACTION",
                    "task_id": "TASK-LOCAL-ACTION",
                    "execution_mode": "local_action",
                    "actions": [
                        {
                            "action_id": "ACTION-001",
                            "action_type": "write_file",
                            "target_path": f"runtime/test_creation/{target_name}",
                            "content": "auto loop api context dir compatibility",
                        }
                    ],
                },
            )
            queue = queue_root / "queue.json"
            write_json(
                queue,
                {
                    "rounds": [
                        {
                            "id": "ROUND-LOCAL-ACTION",
                            "status": "ready",
                            "execution_mode": "local_action",
                            "task_id": "TASK-LOCAL-ACTION",
                            "path": str(package),
                            "depends_on": [],
                        }
                    ]
                },
            )

            result = run_auto_loop(
                max_rounds=1,
                queue_path=queue,
                iteration_dir=root / "runtime" / "iteration_loop",
                results_root=results,
                execution_root=root / "runtime" / "execution_engine",
                verification_dir=root / "runtime" / "verification",
                observer_dir=root / "runtime" / "observer",
                api_context_dir=root / "runtime" / "api_context",
                mode="prepare_only",
            )

            self.assertIn(result["status"], {"completed", "stopped"})

    def test_auto_loop_stops_immediately_on_failure(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = write_package(root / "workbench_execution_queue", "ROUND-LOCAL-ACTION-FAIL")
            write_json(
                package / "ACTION_PACKAGE.json",
                {
                    "round_id": "ROUND-LOCAL-ACTION-FAIL",
                    "task_id": "TASK-LOCAL-ACTION-FAIL",
                    "execution_mode": "local_action",
                    "actions": [
                        {
                            "action_id": "ACTION-001",
                            "action_type": "write_file",
                            "target_path": "scripts/evil.py",
                            "content": "bad",
                        }
                    ],
                },
            )
            queue = root / "workbench_execution_queue" / "queue.json"
            write_json(
                queue,
                {
                    "rounds": [
                        {
                            "id": "ROUND-LOCAL-ACTION-FAIL",
                            "status": "ready",
                            "path": str(package),
                            "depends_on": [],
                            "task_id": "TASK-LOCAL-ACTION-FAIL",
                            "execution_mode": "local_action",
                        }
                    ]
                },
            )

            result = run_auto_loop(
                max_rounds=3,
                queue_path=queue,
                iteration_dir=root / "runtime" / "iteration_loop",
                results_root=root / "runtime" / "results",
                execution_root=root / "runtime" / "execution_engine",
                verification_dir=root / "runtime" / "verification",
                observer_dir=root / "runtime" / "observer",
            )
            queue_after = json.loads(queue.read_text(encoding="utf-8"))

            self.assertEqual(result["status"], "stopped")
            self.assertEqual(result["rounds_run"], 0)
            self.assertEqual(result["stop_reason"], "request_human_decision")
            self.assertEqual(len(queue_after["rounds"]), 1)
            self.assertEqual(queue_after["rounds"][0]["status"], "blocked")
            self.assertFalse((ROOT / "scripts" / "evil.py").exists())

    def test_auto_loop_generates_and_executes_fix_round_after_failure(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            queue_root = root / "workbench_execution_queue"
            package = write_package(queue_root, "ROUND-FAIL-001")
            target_name = f"recovery_missing_{root.name}.txt"
            target = ROOT / "runtime" / "test_creation" / target_name
            if target.exists():
                target.unlink()
            write_action_package(package, target_name, task_id="TASK-FAIL-001")
            queue = queue_root / "queue.json"
            write_json(
                queue,
                {
                    "rounds": [
                        {
                            "id": "ROUND-FAIL-001",
                            "round_id": "ROUND-FAIL-001",
                            "status": "ready",
                            "path": str(package),
                            "depends_on": [],
                            "task_id": "TASK-FAIL-001",
                            "execution_mode": "failure_injection",
                            "failure_type": "missing_file",
                        }
                    ]
                },
            )

            result = run_auto_advance(
                max_rounds=1,
                queue_path=queue,
                iteration_dir=root / "runtime" / "iteration_loop",
                results_root=root / "runtime" / "results",
                execution_root=root / "runtime" / "execution_engine",
                verification_dir=root / "runtime" / "verification",
                observer_dir=root / "runtime" / "observer",
                mode="execute",
                auto_goal=True,
            )
            queue_after = json.loads(queue.read_text(encoding="utf-8"))
            recovery_entries = [item for item in result["history"] if item.get("phase") == "recovery"]
            fix_round = queue_after["rounds"][1]

            self.assertEqual(result["status"], "completed")
            self.assertEqual(result["rounds_run"], 1)
            self.assertEqual(queue_after["rounds"][0]["status"], "failed")
            self.assertEqual(fix_round["status"], "accepted")
            self.assertEqual(fix_round["id"], "ROUND-AUTO-002")
            self.assertTrue(recovery_entries)
            self.assertEqual(recovery_entries[0]["decision"]["decision"], "retry_with_fix")
            fix_action = json.loads((queue_root / "ROUND-AUTO-002" / "ACTION_PACKAGE.json").read_text(encoding="utf-8"))["actions"][0]
            fix_target = ROOT / fix_action["target_path"]
            self.assertEqual(fix_action["action_type"], "write_file")
            self.assertTrue(fix_target.exists())
            self.assertIn("GOAL-REPAIR-002", fix_target.read_text(encoding="utf-8"))

    def test_auto_loop_continues_after_self_healing_fix_round(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            queue_root = root / "workbench_execution_queue"
            package = write_package(queue_root, "ROUND-FAIL-001")
            target_name = f"self_heal_missing_{root.name}.txt"
            target = ROOT / "runtime" / "test_creation" / target_name
            if target.exists():
                target.unlink()
            write_action_package(package, target_name, task_id="TASK-FAIL-001")
            queue = queue_root / "queue.json"
            write_json(
                queue,
                {
                    "rounds": [
                        {
                            "id": "ROUND-FAIL-001",
                            "round_id": "ROUND-FAIL-001",
                            "status": "ready",
                            "path": str(package),
                            "depends_on": [],
                            "task_id": "TASK-FAIL-001",
                            "execution_mode": "failure_injection",
                            "failure_type": "missing_file",
                        }
                    ]
                },
            )

            result = run_auto_loop(
                max_rounds=2,
                queue_path=queue,
                iteration_dir=root / "runtime" / "iteration_loop",
                results_root=root / "runtime" / "results",
                execution_root=root / "runtime" / "execution_engine",
                verification_dir=root / "runtime" / "verification",
                observer_dir=root / "runtime" / "observer",
                mode="execute",
            )
            queue_after = json.loads(queue.read_text(encoding="utf-8"))
            statuses = {item["id"]: item["status"] for item in queue_after["rounds"]}
            recovery_entries = [item for item in result["history"] if item.get("phase") == "recovery"]
            start_rounds = [item.get("round_id") for item in result["history"] if item.get("phase") == "start"]

            self.assertEqual(result["status"], "completed")
            self.assertEqual(result["rounds_run"], 2)
            self.assertEqual(statuses["ROUND-FAIL-001"], "failed")
            self.assertEqual(statuses["ROUND-AUTO-002"], "accepted")
            self.assertEqual(statuses["ROUND-AUTO-003"], "accepted")
            self.assertTrue(recovery_entries)
            self.assertEqual(recovery_entries[0]["decision"]["decision"], "retry_with_fix")
            self.assertIn("ROUND-FAIL-001", start_rounds)
            self.assertIn("ROUND-AUTO-002", start_rounds)
            self.assertIn("ROUND-AUTO-003", start_rounds)
            self.assertLessEqual(len(start_rounds), 3)


if __name__ == "__main__":
    unittest.main()

