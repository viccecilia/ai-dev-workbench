from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.goal_generator import generate_goal_from_state
from scripts.goal_parser import parse_goal_file
from scripts.local_action_registry import validate_action_package_file
from scripts.round_auto_generator import generate_round_from_goal


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def schema() -> dict:
    return {
        "supported_goal_types": ["local_action"],
        "allowed_actions": ["write_file", "append_file", "copy_file", "update_json_value"],
        "forbidden_actions": ["shell_command", "arbitrary_python", "delete_file", "network_request", "database_write"],
        "safe_target_scopes": ["runtime/test_creation/"],
    }


class GoalGeneratorTests(unittest.TestCase):
    def write_strategy(self, root: Path, strategy: str, next_round_type: str) -> Path:
        strategy_path = root / "ROUND_STRATEGY.json"
        write_json(strategy_path, {"strategy": strategy, "next_round_type": next_round_type})
        return strategy_path

    def write_blueprint(self, root: Path, decision: str, layer: str = "") -> Path:
        blueprint_path = root / "PROJECT_BLUEPRINT_STATUS.md"
        blueprint_path.write_text(
            f"""# Project Blueprint Status

## Current Blueprint Phase

- phase: `stabilization`
- strategy: `{decision}`

## Current Layer

{layer or "Stabilization and polish layer"}

## Next Recommendation

- decision: `{decision}`
- reason: test blueprint
""",
            encoding="utf-8",
        )
        return blueprint_path

    def test_accepted_round_generates_new_goal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            queue_path = root / "queue.json"
            schema_path = root / "goal_generation_schema.json"
            goal_path = root / "NEXT_GOAL.md"
            report_path = root / "GOAL_GENERATION_RESULT.json"
            strategy_path = self.write_strategy(root, "expansion", "EXPANSION_ROUND")
            blueprint_path = self.write_blueprint(root, "expand", layer="Execution automation layer")
            write_json(schema_path, schema())
            write_json(
                queue_path,
                {
                    "rounds": [
                        {"id": "ROUND-TEST-008", "status": "accepted", "depends_on": []},
                    ]
                },
            )

            result = generate_goal_from_state(
                queue_path=queue_path,
                schema_path=schema_path,
                goal_path=goal_path,
                report_path=report_path,
                results_root=root / "results",
                verification_root=root / "verification",
                strategy_path=strategy_path,
                blueprint_status_path=blueprint_path,
            )
            parsed = parse_goal_file(goal_path=goal_path, output_path=root / "PARSED_GOAL.json")

            self.assertTrue(result["passed"], result["errors"])
            self.assertTrue(goal_path.exists())
            self.assertEqual(parsed["goal_type"], "local_action")
            self.assertEqual(parsed["action_hint"], "add new isolated local artifact under runtime/test_creation.")
            self.assertEqual(parsed["expected_action_type"], "write_file")
            self.assertEqual(parsed["allowed_actions"], ["write_file"])
            self.assertEqual(parsed["expected_output"], ["runtime/test_creation/round_auto_009_marker.txt"])
            self.assertEqual(result["generated_goal"]["reason"], "previous_round_accepted")

    def test_expansion_strategy_generates_new_task(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            queue_path = root / "queue.json"
            schema_path = root / "goal_generation_schema.json"
            goal_path = root / "NEXT_GOAL.md"
            strategy_path = self.write_strategy(root, "expansion", "EXPANSION_ROUND")
            blueprint_path = self.write_blueprint(root, "expand", layer="Execution automation layer")
            write_json(schema_path, schema())
            write_json(queue_path, {"rounds": [{"id": "ROUND-AUTO-012", "status": "accepted"}]})

            result = generate_goal_from_state(
                queue_path=queue_path,
                schema_path=schema_path,
                goal_path=goal_path,
                strategy_path=strategy_path,
                blueprint_status_path=blueprint_path,
                results_root=root / "results",
            )

            self.assertTrue(result["passed"], result["errors"])
            self.assertEqual(result["generated_goal"]["reason"], "previous_round_accepted")
            self.assertEqual(result["generated_goal"]["goal_id"], "GOAL-AUTO-013")
            self.assertIn("add new", result["generated_goal"]["action_hint"])
            self.assertEqual(result["generated_goal"]["expected_action_type"], "write_file")
            self.assertEqual(result["generated_goal"]["expected_output"], ["runtime/test_creation/round_auto_013_marker.txt"])

    def test_refinement_strategy_generates_repair_task(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            queue_path = root / "queue.json"
            schema_path = root / "goal_generation_schema.json"
            goal_path = root / "NEXT_GOAL.md"
            strategy_path = self.write_strategy(root, "refinement", "FIX_ROUND")
            blueprint_path = self.write_blueprint(root, "repair", layer="Recovery and refinement layer")
            write_json(schema_path, schema())
            write_json(queue_path, {"rounds": [{"id": "ROUND-AUTO-012", "status": "accepted"}]})

            result = generate_goal_from_state(
                queue_path=queue_path,
                schema_path=schema_path,
                goal_path=goal_path,
                strategy_path=strategy_path,
                blueprint_status_path=blueprint_path,
                results_root=root / "results",
            )

            self.assertTrue(result["passed"], result["errors"])
            self.assertEqual(result["generated_goal"]["reason"], "strategy_refinement")
            self.assertEqual(result["generated_goal"]["goal_id"], "GOAL-REPAIR-013")
            self.assertIn("update existing", result["generated_goal"]["action_hint"])
            self.assertEqual(result["generated_goal"]["expected_action_type"], "append_file")
            self.assertEqual(result["generated_goal"]["allowed_actions"], ["append_file", "update_json_value"])
            self.assertEqual(result["generated_goal"]["expected_output"], ["runtime/test_creation/round_repair_013_marker.txt"])

    def test_stabilization_strategy_generates_polish_goal_without_expansion(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            queue_path = root / "queue.json"
            schema_path = root / "goal_generation_schema.json"
            goal_path = root / "NEXT_GOAL.md"
            strategy_path = self.write_strategy(root, "polish", "POLISH_ROUND")
            blueprint_path = self.write_blueprint(root, "polish")
            write_json(schema_path, schema())
            write_json(queue_path, {"rounds": [{"id": "ROUND-AUTO-012", "status": "accepted"}]})

            result = generate_goal_from_state(
                queue_path=queue_path,
                schema_path=schema_path,
                goal_path=goal_path,
                strategy_path=strategy_path,
                blueprint_status_path=blueprint_path,
                results_root=root / "results",
            )

            self.assertTrue(result["passed"], result["errors"])
            self.assertEqual(result["generated_goal"]["reason"], "strategy_stabilization")
            self.assertEqual(result["generated_goal"]["goal_id"], "GOAL-POLISH-013")
            self.assertIn("polish or verify", result["generated_goal"]["action_hint"])
            self.assertEqual(result["generated_goal"]["expected_action_type"], "append_file")
            self.assertEqual(result["generated_goal"]["allowed_actions"], ["append_file"])
            self.assertEqual(result["generated_goal"]["expected_output"], ["runtime/test_creation/round_polish_013_marker.txt"])
            self.assertNotIn("round_auto_013_marker.txt", result["generated_goal"]["expected_output"])

    def test_blueprint_polish_generates_polish_goal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            queue_path = root / "queue.json"
            schema_path = root / "goal_generation_schema.json"
            goal_path = root / "NEXT_GOAL.md"
            strategy_path = self.write_strategy(root, "expansion", "EXPANSION_ROUND")
            blueprint_path = self.write_blueprint(root, "polish")
            write_json(schema_path, schema())
            write_json(queue_path, {"rounds": [{"id": "ROUND-AUTO-012", "status": "accepted"}]})

            result = generate_goal_from_state(
                queue_path=queue_path,
                schema_path=schema_path,
                goal_path=goal_path,
                strategy_path=strategy_path,
                blueprint_status_path=blueprint_path,
                results_root=root / "results",
            )

            self.assertTrue(result["passed"], result["errors"])
            self.assertEqual(result["generated_goal"]["reason"], "strategy_stabilization")
            self.assertEqual(result["generated_goal"]["expected_action_type"], "append_file")
            self.assertEqual(result["generated_goal"]["allowed_actions"], ["append_file"])

    def test_blueprint_expansion_generates_expansion_goal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            queue_path = root / "queue.json"
            schema_path = root / "goal_generation_schema.json"
            goal_path = root / "NEXT_GOAL.md"
            strategy_path = self.write_strategy(root, "polish", "POLISH_ROUND")
            blueprint_path = self.write_blueprint(root, "expand", layer="Execution automation layer")
            write_json(schema_path, schema())
            write_json(queue_path, {"rounds": [{"id": "ROUND-AUTO-012", "status": "accepted"}]})

            result = generate_goal_from_state(
                queue_path=queue_path,
                schema_path=schema_path,
                goal_path=goal_path,
                strategy_path=strategy_path,
                blueprint_status_path=blueprint_path,
                results_root=root / "results",
            )

            self.assertTrue(result["passed"], result["errors"])
            self.assertEqual(result["generated_goal"]["reason"], "previous_round_accepted")
            self.assertEqual(result["generated_goal"]["expected_action_type"], "write_file")
            self.assertEqual(result["generated_goal"]["allowed_actions"], ["write_file"])

    def test_blueprint_overrides_strategy(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            queue_path = root / "queue.json"
            schema_path = root / "goal_generation_schema.json"
            goal_path = root / "NEXT_GOAL.md"
            strategy_path = self.write_strategy(root, "expansion", "EXPANSION_ROUND")
            blueprint_path = self.write_blueprint(root, "polish")
            write_json(schema_path, schema())
            write_json(queue_path, {"rounds": [{"id": "ROUND-AUTO-012", "status": "accepted"}]})

            result = generate_goal_from_state(
                queue_path=queue_path,
                schema_path=schema_path,
                goal_path=goal_path,
                strategy_path=strategy_path,
                blueprint_status_path=blueprint_path,
                results_root=root / "results",
            )

            self.assertTrue(result["passed"], result["errors"])
            self.assertEqual(result["blueprint"]["next_recommendation"], "polish")
            self.assertEqual(result["generated_goal"]["expected_action_type"], "append_file")

    def test_strategy_redirect_generates_new_distinct_target(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            queue_path = root / "queue.json"
            schema_path = root / "goal_generation_schema.json"
            goal_path = root / "NEXT_GOAL.md"
            parsed_goal_path = root / "PARSED_GOAL.json"
            strategy_path = root / "ROUND_STRATEGY.json"
            queue_root = root / "workbench_execution_queue"
            blueprint_path = self.write_blueprint(root, "polish")
            write_json(schema_path, schema())
            write_json(
                strategy_path,
                {
                    "strategy": "expansion_safe",
                    "next_round_type": "EXPANSION_SAFE_ROUND",
                    "strategy_optimization": {
                        "action": "redirect_execution",
                        "new_strategy": "expansion_safe",
                        "policy_adjustments": {
                            "new_strategy": "expansion_safe",
                            "require_distinct_target": True,
                        },
                    },
                },
            )
            write_json(
                queue_path,
                {
                    "rounds": [
                        {"id": "ROUND-AUTO-012", "status": "accepted"},
                    ]
                },
            )

            result = generate_goal_from_state(
                queue_path=queue_path,
                schema_path=schema_path,
                goal_path=goal_path,
                strategy_path=strategy_path,
                blueprint_status_path=blueprint_path,
                results_root=root / "results",
            )
            parsed = parse_goal_file(goal_path=goal_path, output_path=parsed_goal_path)
            round_result = generate_round_from_goal(
                parsed_goal_path=parsed_goal_path,
                queue_root=queue_root,
                report_path=root / "ROUND_GENERATION_RESULT.json",
                strategy_path=strategy_path,
            )
            action_path = queue_root / "ROUND-AUTO-013" / "ACTION_PACKAGE.json"
            registry_result = validate_action_package_file(action_path)

            self.assertTrue(result["passed"], result["errors"])
            self.assertEqual(result["generated_goal"]["reason"], "strategy_redirect_new_target")
            self.assertEqual(parsed["expected_action_type"], "write_file")
            self.assertEqual(parsed["expected_output"], ["runtime/test_creation/round_auto_new_target_013.txt"])
            self.assertNotEqual(parsed["expected_output"], ["runtime/test_creation/round_polish_014_marker.txt"])
            self.assertTrue(round_result["passed"], round_result["errors"])
            self.assertTrue(registry_result["passed"], registry_result["errors"])

    def test_failed_round_generates_repair_goal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            queue_path = root / "queue.json"
            schema_path = root / "goal_generation_schema.json"
            goal_path = root / "NEXT_GOAL.md"
            report_path = root / "GOAL_GENERATION_RESULT.json"
            blueprint_path = self.write_blueprint(root, "repair", layer="Recovery and refinement layer")
            write_json(schema_path, schema())
            write_json(
                queue_path,
                {
                    "rounds": [
                        {"id": "ROUND-TEST-009", "status": "failed", "depends_on": []},
                    ]
                },
            )

            result = generate_goal_from_state(
                queue_path=queue_path,
                schema_path=schema_path,
                goal_path=goal_path,
                report_path=report_path,
                blueprint_status_path=blueprint_path,
            )
            parsed = parse_goal_file(goal_path=goal_path, output_path=root / "PARSED_GOAL.json")

            self.assertTrue(result["passed"], result["errors"])
            self.assertEqual(parsed["goal_id"], "GOAL-REPAIR-010")
            self.assertEqual(parsed["goal_type"], "local_action")
            self.assertEqual(parsed["allowed_actions"], ["write_file"])
            self.assertEqual(result["generated_goal"]["reason"], "previous_round_failed")

    def test_blocked_round_generates_repair_goal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            queue_path = root / "queue.json"
            schema_path = root / "goal_generation_schema.json"
            goal_path = root / "NEXT_GOAL.md"
            blueprint_path = self.write_blueprint(root, "repair", layer="Recovery and refinement layer")
            write_json(schema_path, schema())
            write_json(
                queue_path,
                {
                    "rounds": [
                        {"id": "ROUND-TEST-010", "status": "blocked", "depends_on": []},
                    ]
                },
            )

            result = generate_goal_from_state(queue_path=queue_path, schema_path=schema_path, goal_path=goal_path, blueprint_status_path=blueprint_path)

            self.assertTrue(result["passed"], result["errors"])
            self.assertEqual(result["generated_goal"]["goal_id"], "GOAL-REPAIR-011")
            self.assertEqual(result["generated_goal"]["reason"], "previous_round_blocked")

    def test_next_goal_markdown_is_written_with_required_fields(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            queue_path = root / "queue.json"
            schema_path = root / "goal_generation_schema.json"
            goal_path = root / "NEXT_GOAL.md"
            blueprint_path = self.write_blueprint(root, "expand", layer="Execution automation layer")
            write_json(schema_path, schema())
            write_json(queue_path, {"rounds": [{"id": "ROUND-TEST-001", "status": "accepted"}]})

            generate_goal_from_state(queue_path=queue_path, schema_path=schema_path, goal_path=goal_path, blueprint_status_path=blueprint_path)
            content = goal_path.read_text(encoding="utf-8")

            for label in [
                "Goal ID:",
                "Goal Name:",
                "Goal Type:",
                "Action Hint:",
                "Expected Action Type:",
                "Target Scope:",
                "Allowed Actions:",
                "Forbidden Scope:",
                "Expected Output:",
                "Acceptance Criteria:",
            ]:
                self.assertIn(label, content)

    def test_generator_rejects_schema_that_allows_dangerous_action(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            queue_path = root / "queue.json"
            schema_path = root / "goal_generation_schema.json"
            goal_path = root / "NEXT_GOAL.md"
            blueprint_path = self.write_blueprint(root, "expand", layer="Execution automation layer")
            bad_schema = schema()
            bad_schema["allowed_actions"] = ["write_file", "shell_command"]
            write_json(schema_path, bad_schema)
            write_json(queue_path, {"rounds": [{"id": "ROUND-TEST-001", "status": "accepted"}]})

            result = generate_goal_from_state(queue_path=queue_path, schema_path=schema_path, goal_path=goal_path, blueprint_status_path=blueprint_path)

            self.assertFalse(result["passed"])
            self.assertFalse(goal_path.exists())
            self.assertIn("dangerous actions are allowed by schema: shell_command", result["errors"])

    def test_generated_goal_never_contains_dangerous_action(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            queue_path = root / "queue.json"
            schema_path = root / "goal_generation_schema.json"
            goal_path = root / "NEXT_GOAL.md"
            blueprint_path = self.write_blueprint(root, "expand", layer="Execution automation layer")
            write_json(schema_path, schema())
            write_json(queue_path, {"rounds": [{"id": "ROUND-TEST-001", "status": "accepted"}]})

            result = generate_goal_from_state(queue_path=queue_path, schema_path=schema_path, goal_path=goal_path, blueprint_status_path=blueprint_path)

            self.assertTrue(result["passed"], result["errors"])
            self.assertEqual(set(result["generated_goal"]["allowed_actions"]) & {"shell_command", "arbitrary_python", "delete_file"}, set())

    def fix_goal_for_failure(self, failure_type: str, target_path: str = "runtime/test_creation/fix_target.txt") -> dict:
        root = Path(tempfile.mkdtemp())
        queue_path = root / "queue.json"
        schema_path = root / "goal_generation_schema.json"
        goal_path = root / "NEXT_GOAL.md"
        strategy_path = self.write_strategy(root, "refinement", "FIX_ROUND")
        decision_path = root / "DECISION_RESULT.json"
        blueprint_path = self.write_blueprint(root, "repair", layer="Recovery and refinement layer")
        write_json(schema_path, schema())
        write_json(queue_path, {"rounds": [{"id": "ROUND-FAIL-001", "status": "failed"}]})
        write_json(
            decision_path,
            {
                "decision": "retry_with_fix",
                "failure_type": failure_type,
                "target_path": target_path,
                "round_id": "ROUND-FAIL-001",
            },
        )
        return generate_goal_from_state(
            queue_path=queue_path,
            schema_path=schema_path,
            goal_path=goal_path,
            strategy_path=strategy_path,
            decision_path=decision_path,
            blueprint_status_path=blueprint_path,
            results_root=root / "results",
        )

    def test_content_mismatch_generates_append_fix_goal(self) -> None:
        result = self.fix_goal_for_failure("content_mismatch")

        self.assertTrue(result["passed"], result["errors"])
        self.assertEqual(result["generated_goal"]["reason"], "previous_round_failed")
        self.assertNotIn("failure_type", result["generated_goal"])
        self.assertEqual(result["generated_goal"]["expected_action_type"], "write_file")
        self.assertEqual(result["generated_goal"]["allowed_actions"], ["write_file"])

    def test_missing_output_generates_rebuild_goal(self) -> None:
        result = self.fix_goal_for_failure("missing_output", target_path="runtime/test_creation/missing_target.txt")

        self.assertTrue(result["passed"], result["errors"])
        self.assertEqual(result["generated_goal"]["expected_action_type"], "write_file")
        self.assertEqual(result["generated_goal"]["allowed_actions"], ["write_file"])
        self.assertEqual(result["generated_goal"]["expected_output"], ["runtime/test_creation/round_repair_002_marker.txt"])

    def test_json_mismatch_generates_json_fix_goal(self) -> None:
        result = self.fix_goal_for_failure("json_mismatch", target_path="runtime/test_creation/fix_target.json")

        self.assertTrue(result["passed"], result["errors"])
        self.assertNotIn("failure_type", result["generated_goal"])
        self.assertEqual(result["generated_goal"]["expected_action_type"], "write_file")
        self.assertEqual(result["generated_goal"]["allowed_actions"], ["write_file"])

    def test_partial_execution_generates_completion_goal(self) -> None:
        result = self.fix_goal_for_failure("partial_execution")

        self.assertTrue(result["passed"], result["errors"])
        self.assertNotIn("failure_type", result["generated_goal"])
        self.assertEqual(result["generated_goal"]["expected_action_type"], "write_file")
        self.assertEqual(result["generated_goal"]["allowed_actions"], ["write_file"])

    def test_fix_goal_never_contains_dangerous_action(self) -> None:
        result = self.fix_goal_for_failure("content_mismatch")

        self.assertTrue(result["passed"], result["errors"])
        self.assertEqual(set(result["generated_goal"]["allowed_actions"]) & {"shell_command", "arbitrary_python", "delete_file"}, set())


if __name__ == "__main__":
    unittest.main()
