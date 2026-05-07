from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.local_action_registry import validate_action_package_file
from scripts.round_auto_generator import generate_round_from_goal


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def valid_goal() -> dict:
    return {
        "passed": True,
        "errors": [],
        "goal_id": "GOAL-AUTO-001",
        "goal_name": "Create auto generated marker file",
        "goal_type": "local_action",
        "target_scope": "runtime/test_creation/",
        "allowed_actions": ["write_file"],
        "forbidden_scope": ["scripts/", "ui/", "runtime/kernel/", "*.db"],
        "expected_output": ["runtime/test_creation/round_auto_001_marker.txt"],
        "acceptance_criteria": ["marker file exists", "marker file contains GOAL-AUTO-001"],
    }


def strategy_state(strategy: str, latest_round_id: str = "") -> dict:
    data = {
        "strategy": strategy,
        "next_round_type": f"{strategy.upper()}_ROUND",
    }
    if latest_round_id:
        data["latest_round_id"] = latest_round_id
    return data


class RoundAutoGeneratorTests(unittest.TestCase):
    def test_generates_round_auto_001_directory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            parsed_goal = root / "PARSED_GOAL.json"
            queue_root = root / "workbench_execution_queue"
            write_json(parsed_goal, valid_goal())

            result = generate_round_from_goal(parsed_goal_path=parsed_goal, queue_root=queue_root, report_path=root / "report.json")

            self.assertTrue(result["passed"], result["errors"])
            self.assertEqual(result["round_id"], "ROUND-AUTO-001")
            self.assertTrue((queue_root / "ROUND-AUTO-001").is_dir())

    def test_generates_standard_round_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            parsed_goal = root / "PARSED_GOAL.json"
            queue_root = root / "workbench_execution_queue"
            write_json(parsed_goal, valid_goal())

            generate_round_from_goal(parsed_goal_path=parsed_goal, queue_root=queue_root, report_path=root / "report.json")
            round_dir = queue_root / "ROUND-AUTO-001"

            for name in [
                "ROUND_GOAL.md",
                "TASK_LIST.md",
                "ALLOWED_SCOPE.md",
                "FORBIDDEN_SCOPE.md",
                "VERIFICATION_PLAN.md",
                "ACCEPTANCE_CRITERIA.md",
                "STATUS.json",
                "ACTION_PACKAGE.json",
            ]:
                self.assertTrue((round_dir / name).exists(), name)

    def test_status_json_is_ready(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            parsed_goal = root / "PARSED_GOAL.json"
            queue_root = root / "workbench_execution_queue"
            write_json(parsed_goal, valid_goal())

            generate_round_from_goal(parsed_goal_path=parsed_goal, queue_root=queue_root, report_path=root / "report.json")
            status = json.loads((queue_root / "ROUND-AUTO-001" / "STATUS.json").read_text(encoding="utf-8"))

            self.assertEqual(status["status"], "ready")
            self.assertEqual(status["task_id"], "TASK-AUTO-001-LOCAL-ACTION")

    def test_action_package_is_local_action_and_registry_valid(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            parsed_goal = root / "PARSED_GOAL.json"
            queue_root = root / "workbench_execution_queue"
            write_json(parsed_goal, valid_goal())

            generate_round_from_goal(parsed_goal_path=parsed_goal, queue_root=queue_root, report_path=root / "report.json")
            action_path = queue_root / "ROUND-AUTO-001" / "ACTION_PACKAGE.json"
            action_package = json.loads(action_path.read_text(encoding="utf-8"))
            registry_result = validate_action_package_file(action_path)

            self.assertEqual(action_package["execution_mode"], "local_action")
            self.assertEqual(action_package["task_id"], "TASK-AUTO-001-LOCAL-ACTION")
            self.assertEqual(action_package["actions"][0]["action_id"], "ACTION-AUTO-001-001")
            self.assertTrue(registry_result["passed"], registry_result["errors"])

    def test_queue_json_is_created_when_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            parsed_goal = root / "PARSED_GOAL.json"
            queue_root = root / "workbench_execution_queue"
            queue_path = queue_root / "queue.json"
            write_json(parsed_goal, valid_goal())

            result = generate_round_from_goal(
                parsed_goal_path=parsed_goal,
                queue_root=queue_root,
                queue_path=queue_path,
                report_path=root / "report.json",
            )
            queue = json.loads(queue_path.read_text(encoding="utf-8"))

            self.assertTrue(result["passed"], result["errors"])
            self.assertTrue(queue_path.exists())
            self.assertEqual(queue["rounds"][0]["id"], "ROUND-AUTO-001")
            self.assertEqual(queue["rounds"][0]["status"], "ready")

    def test_queue_json_existing_appends_round(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            parsed_goal = root / "PARSED_GOAL.json"
            queue_root = root / "workbench_execution_queue"
            queue_path = queue_root / "queue.json"
            write_json(parsed_goal, valid_goal())
            write_json(
                queue_path,
                {
                    "current_round": "",
                    "rounds": [{"id": "ROUND-EXISTING", "status": "accepted", "depends_on": []}],
                },
            )

            result = generate_round_from_goal(
                parsed_goal_path=parsed_goal,
                queue_root=queue_root,
                queue_path=queue_path,
                report_path=root / "report.json",
            )
            queue = json.loads(queue_path.read_text(encoding="utf-8"))

            self.assertTrue(result["passed"], result["errors"])
            self.assertEqual([item["id"] for item in queue["rounds"]], ["ROUND-EXISTING", "ROUND-AUTO-001"])

    def test_duplicate_round_id_rejected_by_default(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            parsed_goal = root / "PARSED_GOAL.json"
            queue_root = root / "workbench_execution_queue"
            queue_path = queue_root / "queue.json"
            write_json(parsed_goal, valid_goal())
            write_json(
                queue_path,
                {
                    "current_round": "",
                    "rounds": [{"id": "ROUND-AUTO-001", "status": "accepted", "depends_on": []}],
                },
            )

            result = generate_round_from_goal(
                parsed_goal_path=parsed_goal,
                queue_root=queue_root,
                queue_path=queue_path,
                report_path=root / "report.json",
            )
            queue = json.loads(queue_path.read_text(encoding="utf-8"))

            self.assertFalse(result["passed"])
            self.assertIn("round_id already exists in queue: ROUND-AUTO-001", result["errors"])
            self.assertEqual(queue["rounds"][0]["status"], "accepted")

    def test_overwrite_updates_existing_round_entry(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            parsed_goal = root / "PARSED_GOAL.json"
            queue_root = root / "workbench_execution_queue"
            queue_path = queue_root / "queue.json"
            write_json(parsed_goal, valid_goal())
            write_json(
                queue_path,
                {
                    "current_round": "",
                    "rounds": [{"id": "ROUND-AUTO-001", "status": "blocked", "path": "old", "depends_on": ["X"]}],
                },
            )

            result = generate_round_from_goal(
                parsed_goal_path=parsed_goal,
                queue_root=queue_root,
                queue_path=queue_path,
                report_path=root / "report.json",
                overwrite=True,
            )
            queue = json.loads(queue_path.read_text(encoding="utf-8"))

            self.assertTrue(result["passed"], result["errors"])
            self.assertEqual(queue["rounds"][0]["status"], "ready")
            self.assertEqual(queue["rounds"][0]["task_id"], "TASK-AUTO-001-LOCAL-ACTION")
            self.assertEqual(queue["rounds"][0]["depends_on"], [])

    def test_other_round_statuses_are_not_modified(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            parsed_goal = root / "PARSED_GOAL.json"
            queue_root = root / "workbench_execution_queue"
            queue_path = queue_root / "queue.json"
            write_json(parsed_goal, valid_goal())
            write_json(
                queue_path,
                {
                    "current_round": "",
                    "rounds": [
                        {"id": "ROUND-A", "status": "accepted", "depends_on": []},
                        {"id": "ROUND-B", "status": "blocked", "depends_on": ["ROUND-A"]},
                    ],
                },
            )

            generate_round_from_goal(
                parsed_goal_path=parsed_goal,
                queue_root=queue_root,
                queue_path=queue_path,
                report_path=root / "report.json",
            )
            queue = json.loads(queue_path.read_text(encoding="utf-8"))

            self.assertEqual(queue["rounds"][0]["status"], "accepted")
            self.assertEqual(queue["rounds"][1]["status"], "blocked")
            self.assertEqual(queue["rounds"][2]["status"], "ready")

    def test_unsupported_goal_type_fails_with_reason(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            goal = valid_goal()
            goal["goal_type"] = "shell_task"
            parsed_goal = root / "PARSED_GOAL.json"
            write_json(parsed_goal, goal)

            result = generate_round_from_goal(parsed_goal_path=parsed_goal, queue_root=root / "queue", report_path=root / "report.json")

            self.assertFalse(result["passed"])
            self.assertIn("unsupported goal_type: shell_task", result["errors"])

    def test_dangerous_allowed_action_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            goal = valid_goal()
            goal["allowed_actions"] = ["write_file", "shell_command"]
            parsed_goal = root / "PARSED_GOAL.json"
            write_json(parsed_goal, goal)

            result = generate_round_from_goal(parsed_goal_path=parsed_goal, queue_root=root / "queue", report_path=root / "report.json")

            self.assertFalse(result["passed"])
            self.assertIn("dangerous allowed action is not supported: shell_command", result["errors"])

    def test_expansion_strategy_generates_write_file_new_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            parsed_goal = root / "PARSED_GOAL.json"
            strategy_path = root / "ROUND_STRATEGY.json"
            queue_root = root / "workbench_execution_queue"
            write_json(parsed_goal, valid_goal())
            write_json(strategy_path, strategy_state("expansion"))

            result = generate_round_from_goal(
                parsed_goal_path=parsed_goal,
                queue_root=queue_root,
                report_path=root / "report.json",
                strategy_path=strategy_path,
            )
            action_package = json.loads((queue_root / "ROUND-AUTO-001" / "ACTION_PACKAGE.json").read_text(encoding="utf-8"))
            action = action_package["actions"][0]

            self.assertTrue(result["passed"], result["errors"])
            self.assertEqual(result["strategy"], "expansion")
            self.assertEqual(action["action_type"], "write_file")
            self.assertEqual(action["target_path"], "runtime/test_creation/round_auto_001_marker.txt")

    def test_refinement_strategy_generates_append_file_existing_target(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            goal = valid_goal()
            goal["goal_id"] = "GOAL-REPAIR-002"
            goal["allowed_actions"] = ["append_file", "update_json_value"]
            goal["expected_output"] = ["runtime/test_creation/refinement_existing_for_unit.txt"]
            parsed_goal = root / "PARSED_GOAL.json"
            strategy_path = root / "ROUND_STRATEGY.json"
            queue_root = root / "workbench_execution_queue"
            write_json(parsed_goal, goal)
            write_json(strategy_path, strategy_state("refinement"))

            result = generate_round_from_goal(
                parsed_goal_path=parsed_goal,
                queue_root=queue_root,
                report_path=root / "report.json",
                strategy_path=strategy_path,
            )
            action_package = json.loads((queue_root / "ROUND-AUTO-002" / "ACTION_PACKAGE.json").read_text(encoding="utf-8"))
            action = action_package["actions"][0]

            self.assertTrue(result["passed"], result["errors"])
            self.assertEqual(result["strategy"], "refinement")
            self.assertEqual(action["action_type"], "append_file")
            self.assertEqual(action["target_path"], "runtime/test_creation/refinement_existing_for_unit.txt")

    def test_polish_strategy_reuses_latest_changed_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            existing_target = Path("runtime/test_creation/polish_existing_for_unit.txt")
            workspace_target = Path(__file__).resolve().parents[1] / existing_target
            workspace_target.parent.mkdir(parents=True, exist_ok=True)
            workspace_target.write_text("base", encoding="utf-8")

            goal = valid_goal()
            goal["goal_id"] = "GOAL-POLISH-003"
            goal["allowed_actions"] = ["append_file"]
            goal["expected_output"] = ["runtime/test_creation/polish_new_path_should_not_be_used.txt"]
            parsed_goal = root / "PARSED_GOAL.json"
            strategy_path = root / "ROUND_STRATEGY.json"
            results_root = root / "results"
            queue_root = root / "workbench_execution_queue"
            write_json(parsed_goal, goal)
            write_json(strategy_path, strategy_state("polish", latest_round_id="ROUND-BASE"))
            write_json(results_root / "ROUND-BASE" / "RESULT.json", {"files_changed": [str(existing_target)]})

            result = generate_round_from_goal(
                parsed_goal_path=parsed_goal,
                queue_root=queue_root,
                report_path=root / "report.json",
                strategy_path=strategy_path,
                results_root=results_root,
            )
            action_package = json.loads((queue_root / "ROUND-AUTO-003" / "ACTION_PACKAGE.json").read_text(encoding="utf-8"))
            action = action_package["actions"][0]

            self.assertTrue(result["passed"], result["errors"])
            self.assertEqual(result["strategy"], "polish")
            self.assertEqual(action["action_type"], "append_file")
            self.assertEqual(action["target_path"], str(existing_target).replace("\\", "/"))
            self.assertNotEqual(action["target_path"], "runtime/test_creation/polish_new_path_should_not_be_used.txt")

    def test_strategy_overrides_stale_allowed_action_without_generating_dangerous_action(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            existing_target = Path("runtime/test_creation/polish_stale_allowed_action.txt")
            workspace_target = Path(__file__).resolve().parents[1] / existing_target
            workspace_target.parent.mkdir(parents=True, exist_ok=True)
            workspace_target.write_text("base", encoding="utf-8")

            goal = valid_goal()
            goal["goal_id"] = "GOAL-POLISH-004"
            goal["allowed_actions"] = ["write_file"]
            goal["expected_output"] = ["runtime/test_creation/polish_stale_new_path_should_not_be_used.txt"]
            parsed_goal = root / "PARSED_GOAL.json"
            strategy_path = root / "ROUND_STRATEGY.json"
            results_root = root / "results"
            write_json(parsed_goal, goal)
            write_json(strategy_path, strategy_state("polish", latest_round_id="ROUND-BASE"))
            write_json(results_root / "ROUND-BASE" / "RESULT.json", {"files_changed": [str(existing_target)]})

            result = generate_round_from_goal(
                parsed_goal_path=parsed_goal,
                queue_root=root / "workbench_execution_queue",
                report_path=root / "report.json",
                strategy_path=strategy_path,
                results_root=results_root,
            )
            action_package = json.loads((root / "workbench_execution_queue" / "ROUND-AUTO-004" / "ACTION_PACKAGE.json").read_text(encoding="utf-8"))
            action = action_package["actions"][0]

            self.assertTrue(result["passed"], result["errors"])
            self.assertEqual(action["action_type"], "append_file")
            self.assertEqual(action["target_path"], str(existing_target).replace("\\", "/"))
            self.assertNotEqual(action["action_type"], "write_file")

    def test_fix_goal_expected_action_type_overrides_strategy(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            goal = valid_goal()
            goal["goal_id"] = "GOAL-FIX-007"
            goal["reason"] = "decision_retry_with_fix"
            goal["failure_type"] = "missing_output"
            goal["expected_action_type"] = "write_file"
            goal["allowed_actions"] = ["write_file"]
            goal["expected_output"] = ["runtime/test_creation/fix_missing_output.txt"]
            parsed_goal = root / "PARSED_GOAL.json"
            strategy_path = root / "ROUND_STRATEGY.json"
            queue_root = root / "workbench_execution_queue"
            write_json(parsed_goal, goal)
            write_json(strategy_path, strategy_state("refinement"))

            result = generate_round_from_goal(
                parsed_goal_path=parsed_goal,
                queue_root=queue_root,
                report_path=root / "report.json",
                strategy_path=strategy_path,
            )
            action_package = json.loads((queue_root / "ROUND-AUTO-007" / "ACTION_PACKAGE.json").read_text(encoding="utf-8"))
            action = action_package["actions"][0]

            self.assertTrue(result["passed"], result["errors"])
            self.assertEqual(result["strategy"], "refinement")
            self.assertEqual(action["action_type"], "write_file")
            self.assertEqual(action["target_path"], "runtime/test_creation/fix_missing_output.txt")

    def test_ui_input_goal_generates_codex_round(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            goal = valid_goal()
            goal["goal_id"] = "GOAL-UI-123"
            goal["reason"] = "ui_input"
            goal["action_hint"] = "create smoke marker"
            goal["raw_user_task"] = "请创建 runtime/test_creation/ui_codex_smoke_marker.txt，内容写入 OK"
            goal["expected_output"] = ["runtime/test_creation/ui_codex_smoke_marker.txt"]
            parsed_goal = root / "PARSED_GOAL.json"
            queue_root = root / "workbench_execution_queue"
            write_json(parsed_goal, goal)

            result = generate_round_from_goal(
                parsed_goal_path=parsed_goal,
                queue_root=queue_root,
                report_path=root / "report.json",
            )
            queue = json.loads((queue_root / "queue.json").read_text(encoding="utf-8"))
            status = json.loads((queue_root / "ROUND-CODEX-123" / "STATUS.json").read_text(encoding="utf-8"))

            self.assertTrue(result["passed"], result["errors"])
            self.assertEqual(result["round_id"], "ROUND-CODEX-123")
            self.assertEqual(result["execution_mode"], "codex")
            self.assertFalse((queue_root / "ROUND-CODEX-123" / "ACTION_PACKAGE.json").exists())
            self.assertEqual(queue["rounds"][0]["execution_mode"], "codex")
            self.assertEqual(status["execution_mode"], "codex")
            round_goal = (queue_root / "ROUND-CODEX-123" / "ROUND_GOAL.md").read_text(encoding="utf-8")
            self.assertIn("ui_codex_smoke_marker.txt", round_goal)
            self.assertIn("请创建 runtime/test_creation/ui_codex_smoke_marker.txt", round_goal)

    def test_ui_input_codex_round_preserves_sandbox_allowed_scope(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            goal = valid_goal()
            goal["goal_id"] = "GOAL-UI-124"
            goal["reason"] = "ui_input"
            goal["target_scope"] = "sandbox_projects/china_charter_miniapp_demo/"
            goal["expected_output"] = ["sandbox_projects/china_charter_miniapp_demo/index.html"]
            goal["raw_user_task"] = "创建 sandbox_projects/china_charter_miniapp_demo/index.html"
            parsed_goal = root / "PARSED_GOAL.json"
            queue_root = root / "workbench_execution_queue"
            write_json(parsed_goal, goal)

            result = generate_round_from_goal(
                parsed_goal_path=parsed_goal,
                queue_root=queue_root,
                report_path=root / "report.json",
            )
            allowed_scope = (queue_root / "ROUND-CODEX-124" / "ALLOWED_SCOPE.md").read_text(encoding="utf-8")

            self.assertTrue(result["passed"], result["errors"])
            self.assertIn("sandbox_projects/china_charter_miniapp_demo/", allowed_scope)
            self.assertIn("sandbox_projects/china_charter_miniapp_demo/index.html", allowed_scope)


if __name__ == "__main__":
    unittest.main()
