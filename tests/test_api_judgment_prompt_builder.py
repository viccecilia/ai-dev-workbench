from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.api_judgment_prompt_builder import build_api_judgment_prompt


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


class ApiJudgmentPromptBuilderTests(unittest.TestCase):
    def test_prompt_contains_required_layers_and_output_contract(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            context_pack = root / "API_CONTEXT_PACK.json"
            output = root / "API_JUDGMENT_PROMPT.md"
            write_json(
                context_pack,
                {
                    "round_id": "ROUND-API",
                    "blueprint_context": {"current_phase": "execution"},
                    "roadmap_context": {"current_strategy": "expansion"},
                    "round_context": {"round_id": "ROUND-API"},
                    "task_context": {"task_id": "TASK-API"},
                    "result_context": {"verification_status": "passed", "gate_status": "pass"},
                    "error_context": {"has_error": False, "scope_drift": False},
                    "judgment_request": {
                        "requested_action_options": ["continue", "retry", "supplement_task", "supplement_round", "stop"]
                    },
                },
            )

            result = build_api_judgment_prompt(context_pack_path=context_pack, output_path=output)
            prompt = output.read_text(encoding="utf-8")

            self.assertEqual(result["status"], "prompt_generated")
            self.assertIn("## Blueprint Layer", prompt)
            self.assertIn("## Round Layer", prompt)
            self.assertIn("## Task Layer", prompt)
            self.assertIn("## Result And Verification Layer", prompt)
            self.assertIn("## Error Context", prompt)
            self.assertIn('"decision": "continue|retry|supplement_task|supplement_round|stop"', prompt)
            self.assertIn('"risk_level": "low|medium|high"', prompt)
            self.assertIn("Return only valid JSON", prompt)


if __name__ == "__main__":
    unittest.main()
