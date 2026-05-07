from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.api_judgment_result_parser import parse_api_judgment_result


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


class ApiJudgmentResultParserTests(unittest.TestCase):
    def test_valid_json_response_is_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            response = root / "API_JUDGMENT_RESPONSE.json"
            output = root / "API_JUDGMENT_RESULT.json"
            write_json(
                response,
                {
                    "decision": "continue",
                    "reason": "Gate passed.",
                    "confidence": 0.9,
                    "risk_level": "low",
                    "recommended_next_action": "Run next round.",
                    "required_files": [],
                    "forbidden_actions": [],
                },
            )

            result = parse_api_judgment_result(response_path=response, output_path=output)

            self.assertEqual(result["status"], "accepted")
            self.assertEqual(result["decision"], "continue")
            self.assertEqual(result["errors"], [])
            self.assertTrue(output.exists())

    def test_markdown_fenced_json_response_is_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            response = root / "API_JUDGMENT_RESPONSE.md"
            output = root / "API_JUDGMENT_RESULT.json"
            write_text(
                response,
                """```json
{
  "decision": "stop",
  "reason": "Missing evidence.",
  "confidence": 0.8,
  "risk_level": "high",
  "recommended_next_action": "Request human review.",
  "required_files": ["runtime/verification/VERIFICATION_RESULT.json"],
  "forbidden_actions": ["continue_without_verification"]
}
```""",
            )

            result = parse_api_judgment_result(response_path=response, output_path=output)

            self.assertEqual(result["status"], "accepted")
            self.assertEqual(result["decision"], "stop")
            self.assertEqual(result["risk_level"], "high")

    def test_invalid_json_is_blocked(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            response = root / "API_JUDGMENT_RESPONSE.md"
            write_text(response, "{not json")

            result = parse_api_judgment_result(response_path=response, output_path=root / "result.json")

            self.assertEqual(result["status"], "blocked")
            self.assertIn("invalid_json", result["errors"])

    def test_unknown_decision_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            response = root / "response.json"
            write_json(
                response,
                {
                    "decision": "wander",
                    "reason": "bad",
                    "confidence": 0.5,
                    "risk_level": "low",
                    "recommended_next_action": "",
                    "required_files": [],
                    "forbidden_actions": [],
                },
            )

            result = parse_api_judgment_result(response_path=response, output_path=root / "result.json")

            self.assertEqual(result["status"], "rejected")
            self.assertIn("unknown decision: wander", result["errors"])

    def test_confidence_out_of_range_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            response = root / "response.json"
            write_json(
                response,
                {
                    "decision": "retry",
                    "reason": "bad confidence",
                    "confidence": 1.5,
                    "risk_level": "medium",
                    "recommended_next_action": "",
                    "required_files": [],
                    "forbidden_actions": [],
                },
            )

            result = parse_api_judgment_result(response_path=response, output_path=root / "result.json")

            self.assertEqual(result["status"], "rejected")
            self.assertIn("confidence must be between 0.0 and 1.0", result["errors"])

    def test_unknown_risk_level_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            response = root / "response.json"
            write_json(
                response,
                {
                    "decision": "continue",
                    "reason": "bad risk",
                    "confidence": 0.5,
                    "risk_level": "extreme",
                    "recommended_next_action": "",
                    "required_files": [],
                    "forbidden_actions": [],
                },
            )

            result = parse_api_judgment_result(response_path=response, output_path=root / "result.json")

            self.assertEqual(result["status"], "rejected")
            self.assertIn("unknown risk_level: extreme", result["errors"])


if __name__ == "__main__":
    unittest.main()
