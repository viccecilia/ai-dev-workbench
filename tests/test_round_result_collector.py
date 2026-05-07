from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.round_result_collector import collect_result


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


class RoundResultCollectorTests(unittest.TestCase):
    def test_api_response_generates_standard_result_package(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            task_dir = root / "execution_engine" / "TASK-A"
            task_dir.mkdir(parents=True)
            (task_dir / "API_RESPONSE.md").write_text(
                """Completed.

file: `ui/workbench_control_room.py`

```powershell
python -B -m unittest tests.test_round_queue_runner -v
```
""",
                encoding="utf-8",
            )
            write_json(task_dir / "raw_api_response.json", {"ok": True})
            write_json(task_dir / "execution_engine_result.json", {"status": "action_applied"})
            write_json(task_dir / "ACTION_APPLY_RESULT.json", {"files_changed": ["scripts/round_queue_runner.py"]})

            result = collect_result(
                round_id="ROUND-A",
                task_id="TASK-A",
                execution_root=root / "execution_engine",
                results_root=root / "results",
            )
            result_path = root / "results" / "ROUND-A" / "RESULT.json"
            loaded = json.loads(result_path.read_text(encoding="utf-8"))

            self.assertEqual(result["status"], "collected")
            self.assertEqual(loaded["round_id"], "ROUND-A")
            self.assertEqual(loaded["task_id"], "TASK-A")
            self.assertTrue(loaded["declared_completion"])
            self.assertIn("scripts/round_queue_runner.py", loaded["files_changed"])
            self.assertTrue(loaded["commands_run"])
            self.assertTrue(loaded["tests_run"])
            self.assertIn("API_RESPONSE.md", loaded["source_artifacts"])
            self.assertTrue((root / "results" / "ROUND-A" / "PATCH_SUMMARY.md").exists())
            self.assertTrue((root / "results" / "ROUND-A" / "TEST_OUTPUT.md").exists())
            self.assertTrue((root / "results" / "ROUND-A" / "CONCLUSION.md").exists())
            task_result = root / "results" / "ROUND-A" / "TASK_RESULTS" / "TASK-A.md"
            self.assertTrue(task_result.exists())
            self.assertEqual(loaded["task_result_path"], str(task_result))
            self.assertIn("Task: `TASK-A`", task_result.read_text(encoding="utf-8"))

    def test_missing_api_response_generates_missing_result_status(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            result = collect_result(
                round_id="ROUND-MISSING",
                task_id="TASK-MISSING",
                execution_root=root / "execution_engine",
                results_root=root / "results",
            )
            loaded = json.loads((root / "results" / "ROUND-MISSING" / "RESULT.json").read_text(encoding="utf-8"))

            self.assertEqual(result["status"], "missing_result")
            self.assertFalse(loaded["declared_completion"])
            self.assertIn("API_RESPONSE.md is missing.", loaded["known_risks"])
            self.assertTrue((root / "results" / "ROUND-MISSING" / "TASK_RESULTS" / "TASK-MISSING.md").exists())

    def test_round_id_and_task_id_are_written(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            task_dir = root / "execution_engine" / "TASK-X"
            task_dir.mkdir(parents=True)
            (task_dir / "API_RESPONSE.md").write_text("done", encoding="utf-8")

            result = collect_result(
                round_id="ROUND-X",
                task_id="TASK-X",
                execution_root=root / "execution_engine",
                results_root=root / "results",
            )

            self.assertEqual(result["round_id"], "ROUND-X")
            self.assertEqual(result["task_id"], "TASK-X")

    def test_source_artifacts_records_original_paths(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            task_dir = root / "execution_engine" / "TASK-SRC"
            task_dir.mkdir(parents=True)
            (task_dir / "API_RESPONSE.md").write_text("done", encoding="utf-8")
            write_json(task_dir / "raw_api_response.json", {"raw": True})

            result = collect_result(
                round_id="ROUND-SRC",
                task_id="TASK-SRC",
                execution_root=root / "execution_engine",
                results_root=root / "results",
            )

            self.assertIn("API_RESPONSE.md", result["source_artifacts"])
            self.assertIn("raw_api_response.json", result["source_artifacts"])

    def test_task_result_file_contains_task_level_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            task_dir = root / "execution_engine" / "TASK-EVIDENCE"
            task_dir.mkdir(parents=True)
            (task_dir / "API_RESPONSE.md").write_text(
                """Completed.

path: `runtime/test_creation/evidence.txt`

```powershell
python -B -m unittest tests.test_round_result_collector -v
```
""",
                encoding="utf-8",
            )
            write_json(task_dir / "execution_engine_result.json", {"status": "success"})
            write_json(task_dir / "ACTION_APPLY_RESULT.json", {"files_changed": ["runtime/test_creation/evidence.txt"]})

            result = collect_result(
                round_id="ROUND-EVIDENCE",
                task_id="TASK-EVIDENCE",
                execution_root=root / "execution_engine",
                results_root=root / "results",
            )
            task_result_path = root / "results" / "ROUND-EVIDENCE" / "TASK_RESULTS" / "TASK-EVIDENCE.md"
            content = task_result_path.read_text(encoding="utf-8")

            self.assertEqual(result["task_result_path"], str(task_result_path))
            self.assertIn("Round: `ROUND-EVIDENCE`", content)
            self.assertIn("Task: `TASK-EVIDENCE`", content)
            self.assertIn("runtime/test_creation/evidence.txt", content)
            self.assertIn("python -B -m unittest tests.test_round_result_collector -v", content)


if __name__ == "__main__":
    unittest.main()
