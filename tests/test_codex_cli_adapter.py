from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.codex_cli_adapter import build_execution_request, codex_cli_path, prepare_or_execute_codex, run_codex_cli


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class CodexCliAdapterTests(unittest.TestCase):
    def test_codex_missing_returns_blocked_state(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_text(root / "ROUND-X" / "CODEX_TASK_BRIEF.md", "brief")

            with patch("scripts.codex_cli_adapter.shutil.which", return_value=""):
                request = build_execution_request("ROUND-X", codex_task_root=root, executable="missing-codex")

            self.assertEqual(request["status"], "blocked")
            self.assertIn("CLI not found", request["reason"])
            self.assertFalse(request["codex_cli_available"])

    def test_dry_run_does_not_execute_real_codex(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_text(root / "ROUND-X" / "CODEX_TASK_BRIEF.md", "brief")

            with patch("scripts.codex_cli_adapter.shutil.which", return_value="C:/bin/codex.exe"):
                with patch("scripts.codex_cli_adapter.subprocess.run") as run:
                    result = prepare_or_execute_codex("ROUND-X", codex_task_root=root, dry_run=True, execute=False)

            run.assert_not_called()
            self.assertEqual(result["status"], "dry_run")
            self.assertEqual(result["execution_result"]["status"], "dry_run")

    def test_writes_execution_request_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_text(root / "ROUND-X" / "CODEX_TASK_BRIEF.md", "brief")

            with patch("scripts.codex_cli_adapter.shutil.which", return_value="C:/bin/codex.exe"):
                prepare_or_execute_codex("ROUND-X", codex_task_root=root, dry_run=True, execute=False)

            request_path = root / "ROUND-X" / "CODEX_EXECUTION_REQUEST.json"
            result_path = root / "ROUND-X" / "CODEX_EXECUTION_RESULT.json"
            self.assertTrue(request_path.exists())
            self.assertTrue(result_path.exists())
            request = json.loads(request_path.read_text(encoding="utf-8"))
            self.assertEqual(request["round_id"], "ROUND-X")
            self.assertIn("codex", request["command"][0])
            self.assertIn("--skip-git-repo-check", request["command"])
            self.assertIn("--cd", request["command"])
            self.assertIn("CODEX_TASK_BRIEF.md", request["task_brief_path"])

    def test_missing_task_brief_is_blocked(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            with patch("scripts.codex_cli_adapter.shutil.which", return_value="C:/bin/codex.exe"):
                result = prepare_or_execute_codex("ROUND-X", codex_task_root=root, dry_run=True, execute=False)

            self.assertEqual(result["status"], "blocked")
            self.assertIn("CODEX_TASK_BRIEF.md not found", result["reason"])

    def test_codex_cli_path_prefers_env_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / "codex.exe"
            write_text(exe, "")

            with patch.dict("scripts.codex_cli_adapter.os.environ", {"CODEX_CLI_PATH": str(exe)}, clear=True):
                with patch("scripts.codex_cli_adapter.shutil.which", return_value="C:/bin/codex.exe"):
                    self.assertEqual(codex_cli_path(), str(exe))

    def test_codex_cli_path_falls_back_to_windowsapps(self) -> None:
        with patch.dict("scripts.codex_cli_adapter.os.environ", {}, clear=True):
            with patch("scripts.codex_cli_adapter.localcache_codex_path", return_value=""):
                with patch("scripts.codex_cli_adapter.shutil.which", return_value=""):
                    with patch("scripts.codex_cli_adapter.windowsapps_codex_path", return_value="C:/Program Files/WindowsApps/codex.exe"):
                        self.assertEqual(codex_cli_path(), "C:/Program Files/WindowsApps/codex.exe")

    def test_codex_cli_path_prefers_localcache_before_path(self) -> None:
        with patch.dict("scripts.codex_cli_adapter.os.environ", {}, clear=True):
            with patch("scripts.codex_cli_adapter.localcache_codex_path", return_value="C:/Users/me/Codex/bin/codex.exe"):
                with patch("scripts.codex_cli_adapter.shutil.which", return_value="C:/Program Files/WindowsApps/codex.exe"):
                    self.assertEqual(codex_cli_path(), "C:/Users/me/Codex/bin/codex.exe")

    def test_codex_missing_returns_blocked_when_all_fallbacks_missing(self) -> None:
        with patch.dict("scripts.codex_cli_adapter.os.environ", {}, clear=True):
            with patch("scripts.codex_cli_adapter.localcache_codex_path", return_value=""):
                with patch("scripts.codex_cli_adapter.shutil.which", return_value=""):
                    with patch("scripts.codex_cli_adapter.windowsapps_codex_path", return_value=""):
                        self.assertEqual(codex_cli_path(), "")

    def test_execution_request_uses_resolved_codex_path_in_command(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_text(root / "ROUND-X" / "CODEX_TASK_BRIEF.md", "brief")

            with patch("scripts.codex_cli_adapter.codex_cli_path", return_value="C:/bin/codex.exe"):
                request = build_execution_request("ROUND-X", codex_task_root=root)

            self.assertEqual(request["command"][0], "C:/bin/codex.exe")
            self.assertEqual(request["codex_cli_path"], "C:/bin/codex.exe")

    def test_run_codex_cli_stops_waiting_after_output_package_appears(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = root / "ROUND-X"
            output = package / "codex_output"
            write_text(package / "CODEX_TASK_BRIEF.md", "brief")
            code = (
                "import pathlib, time; "
                f"p=pathlib.Path({str(output)!r}); p.mkdir(parents=True, exist_ok=True); "
                "[p.joinpath(name).write_text('ok', encoding='utf-8') for name in "
                "['RESULT.json','PATCH_SUMMARY.md','TEST_OUTPUT.md','CONCLUSION.md']]; "
                "time.sleep(20)"
            )
            request = {
                "status": "ready",
                "dry_run": False,
                "execute": True,
                "command": [sys.executable, "-c", code],
                "task_package_dir": str(package),
            }

            result = run_codex_cli(request, timeout=10, output_grace_seconds=1)

            self.assertEqual(result["status"], "completed")
            self.assertEqual(result["returncode"], 0)
            self.assertTrue(result["terminated_after_output"])
            self.assertTrue(result["codex_output"]["core_complete"])


if __name__ == "__main__":
    unittest.main()
