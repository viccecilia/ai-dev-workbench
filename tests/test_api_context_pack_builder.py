from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.api_context_pack_builder import build_api_context_pack


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class ApiContextPackBuilderTests(unittest.TestCase):
    def test_builds_json_and_markdown_context_pack(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            round_id = "ROUND-API-CONTEXT"
            project_state = root / "project_state"
            results = root / "results"
            verification = root / "verification"
            iteration = root / "iteration_loop"
            output = root / "api_context"
            queue = root / "queue.json"

            write_json(iteration / "CURRENT_ROUND.json", {"round_id": round_id})
            write_json(
                queue,
                {
                    "rounds": [
                        {
                            "id": round_id,
                            "round_id": round_id,
                            "status": "accepted",
                            "execution_mode": "codex",
                            "task_id": "TASK-API-CONTEXT",
                            "path": "workbench_execution_queue/ROUND-API-CONTEXT",
                            "depends_on": [],
                        }
                    ]
                },
            )
            write_text(project_state / "PROJECT_BLUEPRINT_STATUS.md", "# Blueprint\n\nNext Recommendation: continue")
            write_json(
                project_state / "PROJECT_PROGRESS.json",
                {
                    "project_id": "workbench_self",
                    "current_phase": "execution",
                    "current_strategy": "expansion",
                    "total_rounds": 3,
                    "accepted_rounds": 2,
                    "failed_rounds": 0,
                    "blocked_rounds": 1,
                    "completed_capabilities": ["codex_bridge"],
                    "current_focus": "api_context",
                },
            )
            write_json(project_state / "CURRENT_PHASE.json", {"phase": "execution"})
            write_json(project_state / "ROUND_STRATEGY.json", {"strategy": "expansion", "reason": "continue building"})
            archive = results / round_id
            write_json(
                archive / "RESULT.json",
                {
                    "round_id": round_id,
                    "task_id": "TASK-API-CONTEXT",
                    "status": "collected",
                    "declared_completion": True,
                    "files_changed": ["runtime/api_context/API_CONTEXT_PACK.json"],
                },
            )
            write_text(archive / "ROUND_SUMMARY.md", "# Summary\n\nContext pack generated.")
            write_text(archive / "TEST_OUTPUT.md", "# Tests\n\nOK")
            write_text(archive / "PATCH_SUMMARY.md", "# Patch\n\nAdded builder.")
            write_text(archive / "CONCLUSION.md", "# Conclusion\n\nDone.")
            write_text(archive / "TASK_RESULTS" / "TASK-API-CONTEXT.md", "Status: `success`")
            write_json(verification / "VERIFICATION_RESULT.json", {"round_id": round_id, "verification_status": "passed", "checks": {"scope_clean": True}})
            write_json(verification / "GATE_DECISION.json", {"round_id": round_id, "gate_status": "pass", "next_allowed_action": "continue", "reasons": []})

            pack = build_api_context_pack(
                round_id=round_id,
                output_dir=output,
                results_root=results,
                project_state_dir=project_state,
                verification_dir=verification,
                iteration_dir=iteration,
                queue_path=queue,
            )

            self.assertEqual(pack["round_context"]["round_id"], round_id)
            self.assertEqual(pack["roadmap_context"]["current_strategy"], "expansion")
            self.assertEqual(pack["result_context"]["gate_status"], "pass")
            self.assertEqual(pack["judgment_request"]["requested_action_options"], ["continue", "retry", "supplement_task", "supplement_round", "stop"])
            self.assertEqual(pack["task_context"]["task_results"][0]["task_id"], "TASK-API-CONTEXT")
            self.assertTrue((output / "API_CONTEXT_PACK.json").exists())
            self.assertTrue((output / "API_CONTEXT_PACK.md").exists())

    def test_missing_sources_do_not_crash(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pack = build_api_context_pack(
                round_id="ROUND-MISSING",
                output_dir=root / "api_context",
                results_root=root / "results",
                project_state_dir=root / "project_state",
                verification_dir=root / "verification",
                iteration_dir=root / "iteration_loop",
                queue_path=root / "queue.json",
            )

            self.assertEqual(pack["round_id"], "ROUND-MISSING")
            self.assertTrue(pack["missing_sources"])
            self.assertTrue((root / "api_context" / "API_CONTEXT_PACK.json").exists())
            self.assertTrue((root / "api_context" / "API_CONTEXT_PACK.md").exists())


if __name__ == "__main__":
    unittest.main()
