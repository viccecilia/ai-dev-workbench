from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from scripts.api_smoke_test import append_log, run_smoke_test


class ApiSmokeTestTests(unittest.TestCase):
    def write_config(self, root: Path) -> Path:
        config = {
            "engines": {
                "openai_api": {
                    "api_key_env": "OPENAI_API_KEY",
                    "base_url": "https://api.openai.com/v1",
                    "model": "gpt-test",
                },
                "deepseek_api": {
                    "api_key_env": "DEEPSEEK_API_KEY",
                    "base_url": "https://api.deepseek.com",
                    "model": "deepseek-test",
                },
            }
        }
        path = root / "execution_engine_config.json"
        path.write_text(json.dumps(config), encoding="utf-8")
        return path

    def test_missing_api_key_returns_blocked_and_logs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            config = self.write_config(root)
            log = root / "API_SMOKE_TEST_LOG.json"

            with patch.dict("scripts.api_smoke_test.os.environ", {}, clear=True):
                result = run_smoke_test("openai_api", config_path=config, log_path=log)

            self.assertEqual(result["status"], "blocked")
            self.assertEqual(result["error_type"], "no_api_key")
            self.assertTrue(log.exists())
            entries = json.loads(log.read_text(encoding="utf-8"))["entries"]
            self.assertEqual(entries[-1]["engine"], "openai_api")
            self.assertEqual(entries[-1]["status"], "blocked")

    def test_successful_response_returns_text_without_exposing_key(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            config = self.write_config(root)
            log = root / "API_SMOKE_TEST_LOG.json"
            response = Mock()
            response.read.return_value = json.dumps(
                {"choices": [{"message": {"content": "OK"}}]}
            ).encode("utf-8")
            response.__enter__ = Mock(return_value=response)
            response.__exit__ = Mock(return_value=False)

            with patch.dict("scripts.api_smoke_test.os.environ", {"OPENAI_API_KEY": "secret-value"}, clear=True):
                with patch("scripts.api_smoke_test.request.urlopen", return_value=response) as urlopen:
                    result = run_smoke_test("openai_api", config_path=config, log_path=log)

            self.assertEqual(result["status"], "ok")
            self.assertEqual(result["response_text"], "OK")
            self.assertNotIn("secret-value", json.dumps(result))
            urlopen.assert_called_once()

    def test_invalid_response_is_classified(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            config = self.write_config(root)
            log = root / "API_SMOKE_TEST_LOG.json"
            response = Mock()
            response.read.return_value = json.dumps({"choices": []}).encode("utf-8")
            response.__enter__ = Mock(return_value=response)
            response.__exit__ = Mock(return_value=False)

            with patch.dict("scripts.api_smoke_test.os.environ", {"DEEPSEEK_API_KEY": "secret-value"}, clear=True):
                with patch("scripts.api_smoke_test.request.urlopen", return_value=response):
                    result = run_smoke_test("deepseek_api", config_path=config, log_path=log)

            self.assertEqual(result["status"], "error")
            self.assertEqual(result["error_type"], "invalid_response")

    def test_append_log_keeps_entries(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "API_SMOKE_TEST_LOG.json"

            append_log({"engine": "openai_api", "status": "ok"}, log)
            append_log({"engine": "deepseek_api", "status": "blocked"}, log)

            entries = json.loads(log.read_text(encoding="utf-8"))["entries"]
            self.assertEqual(len(entries), 2)
            self.assertEqual(entries[1]["engine"], "deepseek_api")


if __name__ == "__main__":
    unittest.main()
