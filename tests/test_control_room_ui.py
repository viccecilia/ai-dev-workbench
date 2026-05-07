from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import ui.workbench_control_room as control_room


class ControlRoomUITests(unittest.TestCase):
    def test_run_next_button_command_triggers_runner_only(self) -> None:
        command = control_room.runner_command("run_next")

        self.assertIn("round_queue_runner.py", command[1])
        self.assertIn("--once", command)
        self.assertIn("--mode", command)
        self.assertIn("execute", command)
        self.assertIn("--engine", command)
        self.assertIn("--clear-control", command)

    def test_auto_loop_button_command_triggers_runner_only(self) -> None:
        command = control_room.runner_command("run_auto_loop", engine="deepseek_api")

        self.assertIn("round_queue_runner.py", command[1])
        self.assertIn("--auto-loop", command)
        self.assertIn("--max-rounds", command)
        self.assertIn("5", command)
        self.assertIn("--mode", command)
        self.assertIn("execute", command)
        self.assertIn("--engine", command)
        self.assertIn("deepseek_api", command)
        self.assertIn("--clear-control", command)

    def test_auto_loop_command_targets_pending_round_as_single_round(self) -> None:
        command = control_room.runner_command("run_auto_loop", engine="codex", round_id="ROUND-CODEX-NEW")

        self.assertIn("--auto-loop", command)
        self.assertEqual(command[command.index("--max-rounds") + 1], "1")
        self.assertEqual(command[-2:], ["--round-id", "ROUND-CODEX-NEW"])

    def test_pause_and_stop_call_runner_control_interface(self) -> None:
        pause = control_room.runner_command("pause")
        stop = control_room.runner_command("stop")

        self.assertEqual(pause[-2:], ["--control", "pause"])
        self.assertEqual(stop[-2:], ["--control", "stop"])

    def test_trigger_runner_uses_subprocess_without_queue_editing(self) -> None:
        completed = Mock(returncode=0, stdout="AUTO_ADVANCE_RESULT", stderr="")
        with tempfile.TemporaryDirectory() as tmp, patch("ui.workbench_control_room.ITERATION_LOOP", Path(tmp)), patch(
            "ui.workbench_control_room.subprocess.run",
            return_value=completed,
        ) as run:
            result = control_room.trigger_runner("run_next")

        self.assertTrue(result["succeeded"])
        self.assertIn("active_run", result)
        run.assert_called_once()
        kwargs = run.call_args.kwargs
        self.assertTrue(kwargs["capture_output"])
        self.assertFalse(kwargs["check"])
        self.assertIn("--once", run.call_args.args[0])

    def test_trigger_runner_exports_resolved_codex_cli_path(self) -> None:
        completed = Mock(returncode=0, stdout="AUTO_ADVANCE_RESULT", stderr="")
        with tempfile.TemporaryDirectory() as tmp, patch("ui.workbench_control_room.ITERATION_LOOP", Path(tmp)), patch(
            "ui.workbench_control_room.active_engine",
            return_value="codex",
        ), patch(
            "ui.workbench_control_room.codex_cli_path",
            return_value="C:/Program Files/WindowsApps/codex.exe",
        ), patch("ui.workbench_control_room.subprocess.run", return_value=completed) as run:
            result = control_room.trigger_runner("run_next")

        self.assertTrue(result["succeeded"])
        self.assertEqual(run.call_args.kwargs["env"]["CODEX_CLI_PATH"], "C:/Program Files/WindowsApps/codex.exe")

    def test_auto_loop_starts_background_process_without_waiting(self) -> None:
        process = Mock(pid=12345)
        with tempfile.TemporaryDirectory() as tmp, patch("ui.workbench_control_room.ITERATION_LOOP", Path(tmp)), patch(
            "ui.workbench_control_room.subprocess.Popen",
            return_value=process,
        ) as popen:
            result = control_room.trigger_runner("run_auto_loop")

            self.assertTrue(result["succeeded"])
            self.assertTrue(result["background"])
            self.assertEqual(result["pid"], 12345)
            self.assertTrue((Path(tmp) / "UI_ACTIVE_RUN.json").exists())
            popen.assert_called_once()
            self.assertIn("--auto-loop", popen.call_args.args[0])

    def test_starting_runner_uses_pending_round_over_old_current(self) -> None:
        process = Mock(pid=12345)
        with tempfile.TemporaryDirectory() as tmp, patch(
            "ui.workbench_control_room.ITERATION_LOOP",
            Path(tmp) / "runtime" / "iteration_loop",
        ), patch("ui.workbench_control_room.EXECUTION_QUEUE", Path(tmp) / "queue.json"), patch(
            "ui.workbench_control_room.subprocess.Popen",
            return_value=process,
        ) as popen:
            iteration = Path(tmp) / "runtime" / "iteration_loop"
            iteration.mkdir(parents=True)
            (iteration / "UI_PENDING_ROUND.json").write_text(
                json.dumps({"round_id": "ROUND-CODEX-NEW", "status": "pending_start"}),
                encoding="utf-8",
            )
            (Path(tmp) / "queue.json").write_text(
                json.dumps(
                    {
                        "current_round": "ROUND-CODEX-OLD",
                        "rounds": [
                            {"id": "ROUND-CODEX-OLD", "status": "running"},
                            {"id": "ROUND-AUTO-READY", "status": "ready"},
                            {"id": "ROUND-CODEX-NEW", "status": "ready"},
                        ],
                    }
                ),
                encoding="utf-8",
            )

            result = control_room.trigger_runner("run_auto_loop")

            self.assertTrue(result["succeeded"])
            self.assertEqual(result["active_run"]["round_id"], "ROUND-CODEX-NEW")
            self.assertEqual(
                json.loads((iteration / "UI_RUNNER_STATE.json").read_text(encoding="utf-8"))["round_id"],
                "ROUND-CODEX-NEW",
            )
            self.assertEqual(popen.call_args.args[0][-2:], ["--round-id", "ROUND-CODEX-NEW"])

    def test_starting_runner_clears_previous_ui_residue(self) -> None:
        completed = Mock(returncode=0, stdout="AUTO_ADVANCE_RESULT", stderr="")
        with tempfile.TemporaryDirectory() as tmp, patch("ui.workbench_control_room.ITERATION_LOOP", Path(tmp)), patch(
            "ui.workbench_control_room.subprocess.run",
            return_value=completed,
        ):
            for name in ["AUTO_ADVANCE_RESULT.json", "EXECUTION_REQUEST.json", "EXECUTION_ENGINE_RESULT.json"]:
                (Path(tmp) / name).write_text("{}", encoding="utf-8")

            result = control_room.trigger_runner("run_next")

            self.assertTrue(result["succeeded"])
            self.assertFalse((Path(tmp) / "AUTO_ADVANCE_RESULT.json").exists())
            self.assertFalse((Path(tmp) / "EXECUTION_REQUEST.json").exists())
            self.assertFalse((Path(tmp) / "EXECUTION_ENGINE_RESULT.json").exists())
            self.assertTrue((Path(tmp) / "UI_ACTIVE_RUN.json").exists())
            self.assertGreaterEqual(len(result["cleared_residue"]), 3)

    def test_dashboard_round_selection_prefers_failed_active_codex_round(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, patch("ui.workbench_control_room.ITERATION_LOOP", Path(tmp) / "runtime" / "iteration_loop"), patch(
            "ui.workbench_control_room.EXECUTION_QUEUE",
            Path(tmp) / "queue.json",
        ), patch("ui.workbench_control_room.RUNTIME", Path(tmp) / "runtime"), patch(
            "ui.workbench_control_room.RESULTS",
            Path(tmp) / "runtime" / "results",
        ):
            iteration = Path(tmp) / "runtime" / "iteration_loop"
            iteration.mkdir(parents=True)
            (iteration / "UI_ACTIVE_RUN.json").write_text(
                json.dumps({"run_id": "UI-RUN-UNIT", "round_id": "ROUND-CODEX-ACTIVE", "started_at": "2026-05-07T12:00:00"}),
                encoding="utf-8",
            )
            (iteration / "EXECUTION_REQUEST.json").write_text(json.dumps({"execution_mode": "local_action"}), encoding="utf-8")
            (Path(tmp) / "queue.json").write_text(
                json.dumps(
                    {
                        "current_round": "",
                        "rounds": [
                            {"id": "ROUND-AUTO-OLD", "round_id": "ROUND-AUTO-OLD", "status": "accepted", "execution_mode": "local_action"},
                            {"id": "ROUND-CODEX-ACTIVE", "round_id": "ROUND-CODEX-ACTIVE", "status": "failed", "execution_mode": "codex"},
                        ],
                    }
                ),
                encoding="utf-8",
            )
            result_dir = Path(tmp) / "runtime" / "results" / "ROUND-CODEX-ACTIVE"
            result_dir.mkdir(parents=True)
            (result_dir / "GATE_DECISION.json").write_text(json.dumps({"round_id": "ROUND-CODEX-ACTIVE", "gate_status": "fail"}), encoding="utf-8")

            state = control_room.load_current_state()

            self.assertEqual(state["round_id"], "ROUND-CODEX-ACTIVE")
            self.assertEqual(state["queue_status"], "failed")
            self.assertEqual(state["execution_mode"], "codex")
            self.assertEqual(state["gate_status"], "fail")

    def test_dashboard_round_selection_falls_back_to_queue_current_round_when_no_active_run(self) -> None:
        items = [
            {"id": "ROUND-AUTO-OLD", "round_id": "ROUND-AUTO-OLD", "status": "accepted"},
            {"id": "ROUND-CODEX-LATEST", "round_id": "ROUND-CODEX-LATEST", "status": "failed"},
        ]
        with tempfile.TemporaryDirectory() as tmp, patch("ui.workbench_control_room.ITERATION_LOOP", Path(tmp)), patch(
            "ui.workbench_control_room.load_queue",
            return_value={"current_round": "ROUND-AUTO-CURRENT", "rounds": items},
        ):
            self.assertEqual(control_room.observed_round_id(items), "ROUND-AUTO-CURRENT")

    def test_dashboard_round_selection_prefers_pending_over_final_old_active(self) -> None:
        items = [
            {"id": "ROUND-AUTO-OLD", "round_id": "ROUND-AUTO-OLD", "status": "accepted"},
            {"id": "ROUND-CODEX-NEW", "round_id": "ROUND-CODEX-NEW", "status": "ready"},
        ]
        with tempfile.TemporaryDirectory() as tmp, patch(
            "ui.workbench_control_room.ITERATION_LOOP",
            Path(tmp) / "runtime" / "iteration_loop",
        ), patch("ui.workbench_control_room.EXECUTION_QUEUE", Path(tmp) / "queue.json"):
            iteration = Path(tmp) / "runtime" / "iteration_loop"
            iteration.mkdir(parents=True)
            (iteration / "UI_ACTIVE_RUN.json").write_text(
                json.dumps({"round_id": "ROUND-AUTO-OLD", "status": "starting"}),
                encoding="utf-8",
            )
            (iteration / "UI_PENDING_ROUND.json").write_text(
                json.dumps({"round_id": "ROUND-CODEX-NEW", "status": "pending_start"}),
                encoding="utf-8",
            )
            (Path(tmp) / "queue.json").write_text(json.dumps({"current_round": "", "rounds": items}), encoding="utf-8")

            self.assertEqual(control_room.observed_round_id(items), "ROUND-CODEX-NEW")

    def test_dashboard_round_selection_falls_back_to_latest_codex_before_auto(self) -> None:
        items = [
            {"id": "ROUND-AUTO-OLD", "round_id": "ROUND-AUTO-OLD", "status": "accepted"},
            {"id": "ROUND-CODEX-FAILED", "round_id": "ROUND-CODEX-FAILED", "status": "failed"},
            {"id": "ROUND-AUTO-LATEST", "round_id": "ROUND-AUTO-LATEST", "status": "accepted"},
        ]
        with tempfile.TemporaryDirectory() as tmp, patch("ui.workbench_control_room.ITERATION_LOOP", Path(tmp)), patch(
            "ui.workbench_control_room.load_queue",
            return_value={"current_round": "", "rounds": items},
        ):
            self.assertEqual(control_room.observed_round_id(items), "ROUND-CODEX-FAILED")

    def test_codex_execution_result_is_round_scoped_not_stale_global_auto_result(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, patch("ui.workbench_control_room.RUNTIME", Path(tmp) / "runtime"), patch(
            "ui.workbench_control_room.ITERATION_LOOP",
            Path(tmp) / "runtime" / "iteration_loop",
        ):
            codex_dir = Path(tmp) / "runtime" / "codex_tasks" / "ROUND-CODEX-UNIT"
            codex_dir.mkdir(parents=True)
            (codex_dir / "CODEX_EXECUTION_RESULT.json").write_text(
                json.dumps({"status": "completed", "returncode": 0}),
                encoding="utf-8",
            )
            iteration = Path(tmp) / "runtime" / "iteration_loop"
            iteration.mkdir(parents=True)
            (iteration / "EXECUTION_ENGINE_RESULT.json").write_text(
                json.dumps({"status": "local_action_completed", "returncode": 0}),
                encoding="utf-8",
            )

            result = control_room.execution_result_for_round("ROUND-CODEX-UNIT", {"execution_mode": "codex"})

            self.assertEqual(result["status"], "completed")

    def test_trigger_runner_timeout_returns_status_instead_of_raising(self) -> None:
        timeout = subprocess.TimeoutExpired(cmd=["runner"], timeout=5, output="partial")
        with tempfile.TemporaryDirectory() as tmp, patch("ui.workbench_control_room.ITERATION_LOOP", Path(tmp)), patch(
            "ui.workbench_control_room.subprocess.run",
            side_effect=timeout,
        ):
            result = control_room.trigger_runner("run_next", timeout=5)

        self.assertFalse(result["succeeded"])
        self.assertTrue(result["timed_out"])
        self.assertIn("超过 5 秒", result["stderr"])

    def test_deployment_roadmap_keeps_external_integrations_planned_only(self) -> None:
        roadmap = control_room.deployment_roadmap()
        titles = [item["title"] for item in roadmap]

        self.assertEqual(titles, ["本地运行", "GitHub/Git 管理版本", "服务器部署", "微信 / OpenClaw 指挥与回信"])
        self.assertIn("最后接入", roadmap[-1]["status"])
        self.assertIn("不绕过 Workbench Gate", roadmap[-1]["description"])

    def test_task_input_goal_text_contains_required_contract_fields(self) -> None:
        text = control_room.build_next_goal_text("修复订单解析问题", suffix="022001")

        self.assertIn("Goal ID: GOAL-UI-022001", text)
        self.assertIn("Goal Type: local_action", text)
        self.assertIn("Allowed Actions:\n- write_file", text)
        self.assertIn("Expected Output:\n- runtime/test_creation/ui_task_022001.txt", text)
        self.assertIn("Expected Action Type: write_file", text)
        self.assertIn("Raw User Task:", text)
        self.assertIn("修复订单解析问题", text)

    def test_task_input_goal_text_uses_user_requested_txt_path(self) -> None:
        text = control_room.build_next_goal_text(
            "请创建 runtime/test_creation/ui_codex_smoke_marker.txt，内容写入 OK",
            suffix="022002",
        )

        self.assertIn("Expected Output:\n- runtime/test_creation/ui_codex_smoke_marker.txt", text)
        self.assertIn("Target Scope: runtime/test_creation/", text)
        self.assertIn("ui_codex_smoke_marker.txt", text)

    def test_task_input_goal_text_uses_user_requested_sandbox_scope(self) -> None:
        text = control_room.build_next_goal_text(
            "创建 sandbox_projects/china_charter_miniapp_demo/index.html，并配套 styles.css 和 README.md",
            suffix="022003",
        )

        self.assertIn("Target Scope: sandbox_projects/china_charter_miniapp_demo/", text)
        self.assertIn("Expected Output:\n- sandbox_projects/china_charter_miniapp_demo/index.html", text)

    def test_task_input_goal_text_uses_sandbox_directory_plus_file_list(self) -> None:
        text = control_room.build_next_goal_text(
            "项目路径：\nsandbox_projects/china_charter_landing_v2/\n要求创建：\n- index.html\n- styles.css\n- README.md",
            suffix="022004",
        )

        self.assertIn("Target Scope: sandbox_projects/china_charter_landing_v2/", text)
        self.assertIn("Expected Output:\n- sandbox_projects/china_charter_landing_v2/index.html", text)

    def test_empty_task_input_is_rejected_before_generation(self) -> None:
        result = control_room.generate_round_from_task_input("   ")

        self.assertFalse(result["succeeded"])
        self.assertIn("请输入任务目标", result["error"])

    def test_runner_busy_detects_running_state(self) -> None:
        self.assertTrue(control_room.runner_is_busy({"runner_state": {"status": "running", "live": True}}))
        self.assertFalse(control_room.runner_is_busy({"queue_status": "running", "auto_status": "unknown"}))
        self.assertFalse(control_room.runner_is_busy({"queue_status": "ready", "auto_status": "success"}))

    def test_running_codex_round_waits_for_feedback_before_completion(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, patch("ui.workbench_control_room.RUNTIME", Path(tmp) / "runtime"), patch(
            "ui.workbench_control_room.RESULTS",
            Path(tmp) / "runtime" / "results",
        ):
            state = {
                "round_id": "ROUND-CODEX-UNIT",
                "queue_status": "running",
                "runner_state": {"status": "running", "live": True},
                "result_exists": False,
                "gate_status": "unknown",
                "verification_passed": False,
                "next_allowed_action": "unknown",
            }

            status = control_room.current_operation_status(state)

            self.assertEqual(status["key"], "running")
            self.assertEqual(status["label"], "运行中")
            self.assertIn("等待 Codex 输出", status["detail"])

    def test_complete_codex_output_without_gate_still_shows_running_feedback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, patch("ui.workbench_control_room.RUNTIME", Path(tmp) / "runtime"), patch(
            "ui.workbench_control_room.RESULTS",
            Path(tmp) / "runtime" / "results",
        ):
            output = Path(tmp) / "runtime" / "codex_tasks" / "ROUND-CODEX-UNIT" / "codex_output"
            output.mkdir(parents=True)
            for name in ["RESULT.json", "PATCH_SUMMARY.md", "TEST_OUTPUT.md", "CONCLUSION.md", "ROUND_SUMMARY.md"]:
                (output / name).write_text("ok", encoding="utf-8")
            task_results = output / "TASK_RESULTS"
            task_results.mkdir()
            (task_results / "TASK-CODEX-UNIT_RESULT.md").write_text("ok", encoding="utf-8")
            state = {
                "round_id": "ROUND-CODEX-UNIT",
                "queue_status": "running",
                "runner_state": {"status": "running", "live": True},
                "result_exists": False,
                "gate_status": "unknown",
                "verification_passed": False,
                "next_allowed_action": "unknown",
            }

            status = control_room.current_operation_status(state)

            self.assertEqual(status["key"], "running")
            self.assertIn("等待 Workbench intake", status["detail"])

    def test_execution_dashboard_rows_show_codex_waiting_point(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, patch("ui.workbench_control_room.RUNTIME", Path(tmp) / "runtime"), patch(
            "ui.workbench_control_room.RESULTS",
            Path(tmp) / "runtime" / "results",
        ), patch("ui.workbench_control_room.OBSERVER", Path(tmp) / "runtime" / "observer"):
            state = {
                "round_id": "ROUND-CODEX-UNIT",
                "active_run": {"run_id": "UI-RUN-UNIT", "started_at": "2026-05-07T11:00:00"},
                "round_item": {"path": str(Path(tmp) / "queue" / "ROUND-CODEX-UNIT")},
                "queue_status": "running",
                "runner_state": {"status": "running", "live": True, "pid": 123},
                "execution_mode": "codex",
                "execution_result": {},
                "result_exists": False,
                "result": {},
                "verification": {},
                "verification_status": "unknown",
                "verification_passed": False,
                "gate": {},
                "gate_status": "unknown",
                "next_allowed_action": "unknown",
            }

            rows = control_room.execution_dashboard_rows(state)
            summary = control_room.execution_dashboard_summary(rows)

            self.assertEqual(len(rows), 10)
            self.assertEqual(rows[0]["环节"], "1. 当前任务开始")
            self.assertEqual(rows[0]["状态"], "完成")
            self.assertEqual(rows[1]["环节"], "2. Codex 执行")
            self.assertEqual(rows[1]["状态"], "运行中")
            self.assertEqual(rows[2]["环节"], "3. codex_output 出现")
            self.assertEqual(rows[2]["状态"], "等待")
            self.assertEqual(rows[3]["环节"], "4. runner 不再卡死")
            self.assertEqual(rows[7]["环节"], "8. Scope scanner 范围检查")
            self.assertEqual(summary["overall"], "运行中")
            self.assertIn("Codex 执行", summary["current_step"])

    def test_execution_dashboard_rows_show_failed_verification_with_scope_passed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, patch("ui.workbench_control_room.RUNTIME", Path(tmp) / "runtime"), patch(
            "ui.workbench_control_room.RESULTS",
            Path(tmp) / "runtime" / "results",
        ), patch("ui.workbench_control_room.OBSERVER", Path(tmp) / "runtime" / "observer"), patch(
            "ui.workbench_control_room.EXECUTION_QUEUE",
            Path(tmp) / "queue.json",
        ):
            round_id = "ROUND-CODEX-UNIT"
            output = Path(tmp) / "runtime" / "codex_tasks" / round_id / "codex_output"
            output.mkdir(parents=True)
            for name in ["RESULT.json", "PATCH_SUMMARY.md", "TEST_OUTPUT.md", "CONCLUSION.md", "ROUND_SUMMARY.md"]:
                (output / name).write_text("ok", encoding="utf-8")
            task_results = output / "TASK_RESULTS"
            task_results.mkdir()
            (task_results / "TASK-CODEX-UNIT_RESULT.md").write_text("ok", encoding="utf-8")
            observer = {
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
            }
            (output / "OBSERVER_FILE_CHANGES.json").write_text(json.dumps(observer), encoding="utf-8")
            result_dir = Path(tmp) / "runtime" / "results" / round_id
            result_dir.mkdir(parents=True)
            (result_dir / "RESULT.json").write_text(json.dumps({"status": "collected"}), encoding="utf-8")
            (result_dir / "VERIFICATION_RESULT.json").write_text(
                json.dumps({"status": "failed", "passed": False, "reasons": ["summary quality failed"]}),
                encoding="utf-8",
            )
            (result_dir / "SCOPE_CHECK.json").write_text(
                json.dumps(
                    {
                        "status": "passed",
                        "passed": True,
                        "changed_files": ["sandbox_projects/demo/index.html"],
                        "task_changed_files": ["sandbox_projects/demo/index.html"],
                        "workbench_runtime_files": ["runtime/iteration_loop/UI_RUNNER_STATE.json"],
                        "external_workspace_changes": ["ui/workbench_control_room.py"],
                        "warnings": ["External workspace changes detected during round; not counted as Codex task scope drift: ui/workbench_control_room.py"],
                    }
                ),
                encoding="utf-8",
            )
            (result_dir / "GATE_DECISION.json").write_text(
                json.dumps({"gate_status": "fail", "next_allowed_action": "stop_due_to_failure", "reasons": ["Verification failed."]}),
                encoding="utf-8",
            )
            (Path(tmp) / "queue.json").write_text(json.dumps({"current_round": "", "rounds": []}), encoding="utf-8")
            state = {
                "round_id": round_id,
                "active_run": {"run_id": "UI-RUN-UNIT", "started_at": "2026-05-07T11:00:00", "finished_at": "2026-05-07T11:05:00"},
                "round_item": {"path": str(Path(tmp) / "queue" / round_id)},
                "queue_status": "failed",
                "runner_state": {"status": "exited", "live": False, "pid": 123},
                "execution_mode": "codex",
                "execution_result": {"status": "completed", "returncode": 0},
                "result_exists": True,
                "result": {"status": "collected"},
                "verification": {"status": "failed", "passed": False, "reasons": ["summary quality failed"]},
                "verification_status": "failed",
                "verification_passed": False,
                "gate": {"gate_status": "fail", "reasons": ["Verification failed."]},
                "gate_status": "fail",
                "next_allowed_action": "stop_due_to_failure",
            }

            rows = control_room.execution_dashboard_rows(state)
            summary = control_room.execution_dashboard_summary(rows)

            self.assertEqual(rows[1]["状态"], "完成")
            self.assertEqual(rows[2]["状态"], "完成")
            self.assertEqual(rows[3]["状态"], "完成")
            self.assertEqual(rows[6]["环节"], "7. Verification 独立验证")
            self.assertEqual(rows[6]["状态"], "失败")
            self.assertIn("summary quality failed", rows[6]["说明"])
            self.assertEqual(rows[7]["状态"], "完成")
            self.assertIn("task=1; runtime=1; external=1", rows[7]["说明"])
            self.assertEqual(rows[8]["状态"], "失败")
            self.assertEqual(rows[9]["状态"], "失败")
            self.assertEqual(summary["overall"], "失败/需处理")
            self.assertEqual(summary["current_step"], "7. Verification 独立验证")

    def test_final_local_action_does_not_show_codex_only_steps_as_running(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, patch("ui.workbench_control_room.RUNTIME", Path(tmp) / "runtime"), patch(
            "ui.workbench_control_room.RESULTS",
            Path(tmp) / "runtime" / "results",
        ), patch("ui.workbench_control_room.OBSERVER", Path(tmp) / "runtime" / "observer"), patch(
            "ui.workbench_control_room.EXECUTION_QUEUE",
            Path(tmp) / "queue.json",
        ):
            (Path(tmp) / "queue.json").write_text(json.dumps({"current_round": "", "rounds": []}), encoding="utf-8")
            state = {
                "round_id": "ROUND-AUTO-UNIT",
                "active_run": {"run_id": "UI-RUN-UNIT", "started_at": "2026-05-07T14:00:00", "finished_at": "2026-05-07T14:02:00"},
                "round_item": {"path": str(Path(tmp) / "queue" / "ROUND-AUTO-UNIT")},
                "queue_status": "accepted",
                "runner_state": {"status": "exited", "live": False, "pid": 123},
                "execution_mode": "local_action",
                "execution_result": {"status": "local_action_completed", "returncode": 0},
                "result_exists": True,
                "result": {"status": "collected"},
                "verification": {"status": "unknown"},
                "verification_status": "unknown",
                "verification_passed": False,
                "gate": {"gate_status": "pass", "next_allowed_action": "start_next_ready_round"},
                "gate_status": "pass",
                "next_allowed_action": "start_next_ready_round",
            }

            rows = control_room.execution_dashboard_rows(state)
            summary = control_room.execution_dashboard_summary(rows)

            self.assertEqual(rows[2]["状态"], "跳过")
            self.assertEqual(rows[5]["状态"], "跳过")
            self.assertEqual(rows[6]["状态"], "跳过")
            self.assertEqual(rows[7]["状态"], "跳过")
            self.assertEqual(rows[8]["状态"], "完成")
            self.assertEqual(rows[9]["状态"], "完成")
            self.assertEqual(summary["overall"], "OK")
            self.assertEqual(summary["resolved"], 10)
            self.assertEqual(summary["percent"], 100)

    def test_execution_stepper_renders_status_classes(self) -> None:
        rows = [
            {"环节": "1. 当前任务开始", "状态": "完成", "负责人": "Workbench", "证据": "-", "说明": "-"},
            {"环节": "2. Codex 执行", "状态": "运行中", "负责人": "Codex", "证据": "-", "说明": "-"},
            {"环节": "3. codex_output 出现", "状态": "跳过", "负责人": "Codex", "证据": "-", "说明": "-"},
            {"环节": "4. Gate 判定", "状态": "失败", "负责人": "Workbench", "证据": "-", "说明": "-"},
        ]

        html = control_room.render_execution_stepper_html(rows)

        self.assertIn("flow-stepper", html)
        self.assertIn("flow-step done", html)
        self.assertIn("flow-step running", html)
        self.assertIn("flow-step skipped", html)
        self.assertIn("flow-step failed", html)
        self.assertNotIn("\n            <div", html)

    def test_lifecycle_status_confirms_accepted_end(self) -> None:
        state = {
            "round_id": "ROUND-AUTO-UNIT",
            "active_run": {"started_at": "2026-05-07T14:00:00", "finished_at": "2026-05-07T14:02:00"},
            "runner_state": {"live": False},
            "queue_status": "accepted",
            "gate_status": "pass",
        }
        summary = {"current_step": "10. Queue 最终收敛", "current_status": "完成", "resolved": 10, "total": 10}

        status = control_room.execution_lifecycle_status(state, summary)
        html = control_room.render_lifecycle_banner_html(status)

        self.assertEqual(status["phase"], "ended")
        self.assertEqual(status["css"], "accepted")
        self.assertIn("已结束：Accepted", status["title"])
        self.assertIn("runner_live=False", status["detail"])
        self.assertIn("lifecycle-banner accepted", html)

    def test_lifecycle_status_confirms_failed_end(self) -> None:
        state = {
            "round_id": "ROUND-CODEX-UNIT",
            "active_run": {"started_at": "2026-05-07T14:00:00", "finished_at": "2026-05-07T14:02:00"},
            "runner_state": {"live": False},
            "queue_status": "failed",
            "gate_status": "fail",
        }
        summary = {"current_step": "7. Verification 独立验证", "current_status": "失败", "resolved": 7, "total": 10}

        status = control_room.execution_lifecycle_status(state, summary)

        self.assertEqual(status["phase"], "ended")
        self.assertEqual(status["css"], "failed")
        self.assertIn("已结束：Failed", status["title"])

    def test_lifecycle_status_reports_running_until_runner_exits(self) -> None:
        state = {
            "round_id": "ROUND-CODEX-UNIT",
            "active_run": {"started_at": "2026-05-07T14:00:00"},
            "runner_state": {"live": True, "pid": 123},
            "queue_status": "running",
            "gate_status": "unknown",
        }
        summary = {"current_step": "2. Codex 执行", "current_status": "运行中", "resolved": 1, "total": 10}

        status = control_room.execution_lifecycle_status(state, summary)

        self.assertEqual(status["phase"], "running")
        self.assertIn("pid=123", status["detail"])

    def test_lifecycle_status_reports_ready_as_not_started(self) -> None:
        state = {
            "round_id": "ROUND-CODEX-READY",
            "active_run": {"started_at": "2026-05-07T14:00:00"},
            "runner_state": {"live": False},
            "queue_status": "ready",
            "gate_status": "unknown",
        }
        summary = {"current_step": "2. Codex 謇ｧ陦・", "current_status": "遲牙ｾ・", "resolved": 1, "total": 10}

        status = control_room.execution_lifecycle_status(state, summary)

        self.assertEqual(status["phase"], "ready")
        self.assertIn("未开始", status["title"])
        self.assertIn("queue=ready", status["detail"])

    def test_dashboard_auto_refresh_only_for_active_non_final_runs(self) -> None:
        self.assertTrue(
            control_room.dashboard_should_auto_refresh(
                {
                    "active_run": {"started_at": "2026-05-07T14:00:00"},
                    "runner_state": {"live": True},
                    "queue_status": "running",
                    "gate_status": "unknown",
                }
            )
        )
        self.assertTrue(
            control_room.dashboard_should_auto_refresh(
                {
                    "active_run": {"started_at": "2026-05-07T14:00:00"},
                    "runner_state": {"live": False},
                    "queue_status": "running",
                    "gate_status": "unknown",
                }
            )
        )
        self.assertFalse(
            control_room.dashboard_should_auto_refresh(
                {
                    "active_run": {},
                    "runner_state": {"live": False},
                    "queue_status": "ready",
                    "gate_status": "unknown",
                }
            )
        )
        self.assertTrue(
            control_room.dashboard_should_auto_refresh(
                {
                    "active_run": {"started_at": "2026-05-07T14:00:00"},
                    "runner_state": {"live": False},
                    "queue_status": "ready",
                    "gate_status": "unknown",
                }
            )
        )
        self.assertFalse(
            control_room.dashboard_should_auto_refresh(
                {
                    "active_run": {"started_at": "2026-05-07T14:00:00", "finished_at": "2026-05-07T14:02:00"},
                    "runner_state": {"live": False},
                    "queue_status": "failed",
                    "gate_status": "fail",
                }
            )
        )

    def test_execution_dashboard_summary_is_ok_when_all_steps_complete(self) -> None:
        rows = [
            {"环节": f"{index}. step", "状态": "完成", "负责人": "Workbench", "证据": "-", "说明": "-"}
            for index in range(1, 11)
        ]

        summary = control_room.execution_dashboard_summary(rows)

        self.assertEqual(summary["overall"], "OK")
        self.assertEqual(summary["done"], 10)
        self.assertEqual(summary["percent"], 100)

    def test_workbench_script_forces_utf8_subprocess_output(self) -> None:
        completed = Mock(returncode=0, stdout="{}", stderr="")
        with patch("ui.workbench_control_room.subprocess.run", return_value=completed) as run:
            result = control_room.run_workbench_script(["scripts/goal_parser.py"])

        self.assertTrue(result["succeeded"])
        self.assertEqual(run.call_args.kwargs["env"]["PYTHONIOENCODING"], "utf-8")

    def test_engine_config_reads_and_writes_active_engine_only(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "execution_engine_config.json"
            original = {
                "active_engine": "manual_chatgpt_plus",
                "engines": {
                    "manual_chatgpt_plus": {"enabled": True, "type": "manual"},
                    "openai_api": {"enabled": True, "type": "api"},
                    "deepseek_api": {"enabled": True, "type": "openai_compatible_api"},
                    "codex": {"enabled": True, "type": "manual_or_cli"},
                },
                "safety_rules": {"never_auto_apply_without_review": True},
            }
            path.write_text(json.dumps(original), encoding="utf-8")

            result = control_room.write_active_engine("deepseek_api", path=path)
            updated = json.loads(path.read_text(encoding="utf-8"))

            self.assertTrue(result["succeeded"])
            self.assertEqual(updated["active_engine"], "deepseek_api")
            self.assertEqual(updated["engines"], original["engines"])
            self.assertEqual(updated["safety_rules"], original["safety_rules"])

    def test_active_engine_falls_back_to_manual_when_config_missing(self) -> None:
        self.assertEqual(control_room.active_engine({}), "manual_chatgpt_plus")

    def test_engine_connectivity_does_not_expose_key_values(self) -> None:
        with patch.dict("ui.workbench_control_room.os.environ", {"OPENAI_API_KEY": "secret-value"}, clear=True):
            result = control_room.engine_connectivity_status("openai_api")

        self.assertTrue(result["available"])
        self.assertNotIn("secret-value", result["detail"])
        self.assertIn("OPENAI_API_KEY", result["detail"])

    def test_codex_connectivity_uses_resolved_cli_path(self) -> None:
        with patch("ui.workbench_control_room.codex_cli_path", return_value="C:/Program Files/WindowsApps/codex.exe"):
            result = control_room.engine_connectivity_status("codex")

        self.assertTrue(result["available"])
        self.assertIn("codex.exe", result["detail"])

    def test_api_smoke_test_command_targets_selected_engine(self) -> None:
        command = control_room.api_smoke_test_command("deepseek_api")

        self.assertIn("api_smoke_test.py", command[1])
        self.assertEqual(command[-2:], ["--engine", "deepseek_api"])

    def test_run_api_smoke_test_rejects_non_api_engine(self) -> None:
        result = control_room.run_api_smoke_test("codex")

        self.assertFalse(result["succeeded"])
        self.assertEqual(result["result"]["error_type"], "unsupported_engine")

    def test_run_api_smoke_test_parses_json_output(self) -> None:
        completed = Mock(
            returncode=0,
            stdout=json.dumps({"status": "ok", "response_text": "OK", "latency_ms": 12}),
            stderr="",
        )
        with patch("ui.workbench_control_room.subprocess.run", return_value=completed):
            result = control_room.run_api_smoke_test("openai_api")

        self.assertTrue(result["succeeded"])
        self.assertEqual(result["result"]["response_text"], "OK")


if __name__ == "__main__":
    unittest.main()
