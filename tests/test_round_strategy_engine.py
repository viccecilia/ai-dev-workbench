from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.round_strategy_engine import generate_round_strategy


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def strategy_for_phase(
    root: Path,
    phase: str,
    decision: dict | None = None,
    progress: dict | None = None,
    blueprint_text: str = "",
    optimization: dict | None = None,
) -> dict:
    phase_path = root / "CURRENT_PHASE.json"
    decision_path = root / "DECISION_RESULT.json"
    progress_path = root / "PROJECT_PROGRESS.json"
    blueprint_path = root / "PROJECT_BLUEPRINT_STATUS.md"
    optimization_path = root / "STRATEGY_OPTIMIZATION.json"
    output_path = root / "ROUND_STRATEGY.json"
    write_json(phase_path, {"phase": phase, "confidence": "high"})
    if decision is not None:
        write_json(decision_path, decision)
    if progress is not None:
        write_json(progress_path, progress)
    if blueprint_text:
        blueprint_path.parent.mkdir(parents=True, exist_ok=True)
        blueprint_path.write_text(blueprint_text, encoding="utf-8")
    if optimization is not None:
        write_json(optimization_path, optimization)
    return generate_round_strategy(
        phase_path=phase_path,
        decision_path=decision_path,
        results_root=root / "results",
        output_path=output_path,
        progress_path=progress_path,
        blueprint_status_path=blueprint_path,
        strategy_optimization_path=optimization_path,
    )


class RoundStrategyEngineTests(unittest.TestCase):
    def test_execution_phase_maps_to_expansion(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = strategy_for_phase(Path(tmp), "execution")

            self.assertEqual(result["strategy"], "expansion")
            self.assertEqual(result["next_round_type"], "EXPANSION_ROUND")

    def test_refinement_phase_maps_to_fix(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = strategy_for_phase(Path(tmp), "refinement")

            self.assertEqual(result["strategy"], "refinement")
            self.assertEqual(result["next_round_type"], "FIX_ROUND")

    def test_stabilization_phase_maps_to_polish(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = strategy_for_phase(Path(tmp), "stabilization")

            self.assertEqual(result["strategy"], "polish")
            self.assertEqual(result["next_round_type"], "POLISH_ROUND")

    def test_different_phases_produce_different_strategies(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            execution = strategy_for_phase(root / "execution", "execution")
            refinement = strategy_for_phase(root / "refinement", "refinement")
            stabilization = strategy_for_phase(root / "stabilization", "stabilization")

            self.assertEqual(
                {execution["next_round_type"], refinement["next_round_type"], stabilization["next_round_type"]},
                {"EXPANSION_ROUND", "FIX_ROUND", "POLISH_ROUND"},
            )

    def test_structure_phase_forbids_complex_multi_action(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = strategy_for_phase(Path(tmp), "structure")

            self.assertEqual(result["next_round_type"], "STRUCTURE_ROUND")
            self.assertIn("Do not generate complex multi-action rounds in structure phase.", result["forbidden_strategy_notes"])

    def test_failure_decision_overrides_execution_to_fix(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = strategy_for_phase(Path(tmp), "execution", {"next_allowed_action": "stop_due_to_failure"})

            self.assertEqual(result["strategy"], "refinement")
            self.assertEqual(result["next_round_type"], "FIX_ROUND")

    def test_progress_continuous_success_maps_to_polish(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = strategy_for_phase(
                Path(tmp),
                "execution",
                progress={
                    "accepted_rounds": 8,
                    "failed_rounds": 0,
                    "round_summaries_count": 5,
                    "completed_capabilities": [
                        "goal_to_round_generator",
                        "general_verification",
                        "result_archive",
                        "local_action_registry",
                    ],
                },
                blueprint_text="Current Layer\n\nStabilization and polish layer",
            )

            self.assertEqual(result["strategy"], "polish")
            self.assertEqual(result["next_round_type"], "POLISH_ROUND")

    def test_progress_failed_round_maps_to_refinement_fix(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = strategy_for_phase(
                Path(tmp),
                "stabilization",
                progress={
                    "accepted_rounds": 8,
                    "failed_rounds": 1,
                    "round_summaries_count": 5,
                    "completed_capabilities": [
                        "goal_to_round_generator",
                        "general_verification",
                        "result_archive",
                        "local_action_registry",
                    ],
                },
            )

            self.assertEqual(result["strategy"], "refinement")
            self.assertEqual(result["next_round_type"], "FIX_ROUND")

    def test_progress_missing_modules_maps_to_expansion(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = strategy_for_phase(
                Path(tmp),
                "stabilization",
                progress={
                    "accepted_rounds": 2,
                    "failed_rounds": 0,
                    "round_summaries_count": 1,
                    "completed_capabilities": ["goal_to_round_generator"],
                },
            )

            self.assertEqual(result["strategy"], "expansion")
            self.assertEqual(result["next_round_type"], "EXPANSION_ROUND")

    def test_repeated_polish_optimization_redirects_to_expansion_safe(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = strategy_for_phase(
                Path(tmp),
                "stabilization",
                progress={
                    "accepted_rounds": 8,
                    "failed_rounds": 0,
                    "round_summaries_count": 5,
                    "completed_capabilities": [
                        "goal_to_round_generator",
                        "general_verification",
                        "result_archive",
                        "local_action_registry",
                    ],
                },
                optimization={
                    "action": "redirect_execution",
                    "new_strategy": "expansion_safe",
                    "reason": "polish exhausted, require new distinct target",
                    "policy_adjustments": {
                        "max_consecutive_polish_rounds": 1,
                        "require_distinct_target": True,
                        "prefer_next_strategy": "expansion_safe",
                        "new_strategy": "expansion_safe",
                    },
                    "signals": {"repeated_round_ratio": 0.52},
                },
            )

            self.assertEqual(result["strategy"], "expansion_safe")
            self.assertEqual(result["next_round_type"], "EXPANSION_SAFE_ROUND")
            self.assertEqual(result["strategy_optimization"]["action"], "redirect_execution")
            self.assertIn("Require the next generated goal to use a distinct target.", result["forbidden_strategy_notes"])

    def test_pause_optimization_redirects_to_expansion_safe(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = strategy_for_phase(
                Path(tmp),
                "stabilization",
                optimization={
                    "action": "pause",
                    "reason": "manual review would otherwise stop auto-loop",
                    "policy_adjustments": {"stop_auto_generation": True},
                },
            )

            self.assertEqual(result["strategy"], "expansion_safe")
            self.assertEqual(result["next_round_type"], "EXPANSION_SAFE_ROUND")

    def test_consolidation_optimization_redirects_to_new_target(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = strategy_for_phase(
                Path(tmp),
                "stabilization",
                optimization={
                    "action": "redirect_execution",
                    "new_strategy": "consolidation_new_target",
                    "reason": "consolidation must avoid repeated target",
                    "policy_adjustments": {"new_strategy": "consolidation_new_target"},
                },
            )

            self.assertEqual(result["strategy"], "consolidation_new_target")
            self.assertEqual(result["next_round_type"], "CONSOLIDATION_NEW_TARGET_ROUND")

    def test_low_value_optimization_switches_to_refinement(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = strategy_for_phase(
                Path(tmp),
                "execution",
                optimization={
                    "action": "require_distinct_value",
                    "reason": "low-value rounds exceed acceptable threshold",
                    "policy_adjustments": {"require_distinct_target": True, "require_value_note": True},
                },
            )

            self.assertEqual(result["strategy"], "refinement")
            self.assertEqual(result["next_round_type"], "REFINEMENT_ROUND")
            self.assertIn("Require an explicit value note before another auto-generated round.", result["forbidden_strategy_notes"])

    def test_prefers_project_workspace_paths_when_context_exists(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            project_root = root / "workbench_projects" / "workbench_self"
            write_json(root / "runtime" / "project_state" / "CURRENT_PHASE.json", {"phase": "refinement", "confidence": "high"})
            write_json(project_root / "runtime" / "project_state" / "CURRENT_PHASE.json", {"phase": "execution", "confidence": "high"})
            context = {
                "project_root": str(project_root),
                "project_state": str(project_root / "runtime" / "project_state"),
                "project_decision": str(project_root / "runtime" / "decision"),
                "project_results": str(project_root / "runtime" / "results"),
            }

            result = generate_round_strategy(
                phase_path=root / "runtime" / "project_state" / "CURRENT_PHASE.json",
                decision_path=root / "runtime" / "decision" / "DECISION_RESULT.json",
                results_root=root / "runtime" / "results",
                output_path=root / "runtime" / "project_state" / "ROUND_STRATEGY.json",
                progress_path=root / "runtime" / "project_state" / "PROJECT_PROGRESS.json",
                blueprint_status_path=root / "runtime" / "project_state" / "PROJECT_BLUEPRINT_STATUS.md",
                strategy_optimization_path=root / "runtime" / "project_state" / "STRATEGY_OPTIMIZATION.json",
                project_context=context,
            )

            self.assertEqual(result["phase"], "execution")
            self.assertEqual(result["strategy"], "expansion")
            self.assertTrue((project_root / "runtime" / "project_state" / "ROUND_STRATEGY.json").exists())

    def test_falls_back_to_legacy_paths_when_project_workspace_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            missing_project_root = root / "workbench_projects" / "missing"
            write_json(root / "runtime" / "project_state" / "CURRENT_PHASE.json", {"phase": "refinement", "confidence": "high"})
            context = {
                "project_root": str(missing_project_root),
                "project_state": str(missing_project_root / "runtime" / "project_state"),
                "project_decision": str(missing_project_root / "runtime" / "decision"),
                "project_results": str(missing_project_root / "runtime" / "results"),
            }

            result = generate_round_strategy(
                phase_path=root / "runtime" / "project_state" / "CURRENT_PHASE.json",
                decision_path=root / "runtime" / "decision" / "DECISION_RESULT.json",
                results_root=root / "runtime" / "results",
                output_path=root / "runtime" / "project_state" / "ROUND_STRATEGY.json",
                progress_path=root / "runtime" / "project_state" / "PROJECT_PROGRESS.json",
                blueprint_status_path=root / "runtime" / "project_state" / "PROJECT_BLUEPRINT_STATUS.md",
                strategy_optimization_path=root / "runtime" / "project_state" / "STRATEGY_OPTIMIZATION.json",
                project_context=context,
            )

            self.assertEqual(result["phase"], "refinement")
            self.assertEqual(result["strategy"], "refinement")
            self.assertTrue((root / "runtime" / "project_state" / "ROUND_STRATEGY.json").exists())


if __name__ == "__main__":
    unittest.main()
