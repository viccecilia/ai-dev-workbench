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

    def test_pause_and_stop_call_runner_control_interface(self) -> None:
        pause = control_room.runner_command("pause")
        stop = control_room.runner_command("stop")

        self.assertEqual(pause[-2:], ["--control", "pause"])
        self.assertEqual(stop[-2:], ["--control", "stop"])

    def test_trigger_runner_uses_subprocess_without_queue_editing(self) -> None:
        completed = Mock(returncode=0, stdout="AUTO_ADVANCE_RESULT", stderr="")
        with patch("ui.workbench_control_room.subprocess.run", return_value=completed) as run:
            result = control_room.trigger_runner("run_next")

        self.assertTrue(result["succeeded"])
        run.assert_called_once()
        kwargs = run.call_args.kwargs
        self.assertTrue(kwargs["capture_output"])
        self.assertFalse(kwargs["check"])
        self.assertIn("--once", run.call_args.args[0])

    def test_trigger_runner_exports_resolved_codex_cli_path(self) -> None:
        completed = Mock(returncode=0, stdout="AUTO_ADVANCE_RESULT", stderr="")
        with patch("ui.workbench_control_room.active_engine", return_value="codex"), patch(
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
        popen.assert_called_once()
        self.assertIn("--auto-loop", popen.call_args.args[0])

    def test_trigger_runner_timeout_returns_status_instead_of_raising(self) -> None:
        timeout = subprocess.TimeoutExpired(cmd=["runner"], timeout=5, output="partial")
        with patch("ui.workbench_control_room.subprocess.run", side_effect=timeout):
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
