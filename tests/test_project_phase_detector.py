from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.project_phase_detector import detect_project_phase


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def write_schema(path: Path) -> None:
    write_json(
        path,
        {
            "phases": {
                "blueprint": {},
                "structure": {},
                "execution": {},
                "refinement": {},
                "stabilization": {},
                "product": {},
            }
        },
    )


def detect(root: Path, queue: dict) -> dict:
    queue_path = root / "queue.json"
    schema_path = root / "project_phase_schema.json"
    output_path = root / "CURRENT_PHASE.json"
    write_json(queue_path, queue)
    write_schema(schema_path)
    return detect_project_phase(
        queue_path=queue_path,
        results_root=root / "results",
        output_path=output_path,
        schema_path=schema_path,
    )


class ProjectPhaseDetectorTests(unittest.TestCase):
    def test_no_round_detects_blueprint(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            result = detect(root, {"rounds": []})

            self.assertEqual(result["phase"], "blueprint")
            self.assertEqual(result["confidence"], "high")
            self.assertTrue((root / "CURRENT_PHASE.json").exists())

    def test_round_exists_but_not_executed_detects_structure(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            result = detect(root, {"rounds": [{"id": "ROUND-A", "status": "ready"}]})

            self.assertEqual(result["phase"], "structure")
            self.assertEqual(result["signals"]["ready_count"], 1)

    def test_accepted_round_detects_execution(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            result = detect(root, {"rounds": [{"id": "ROUND-A", "status": "accepted"}]})

            self.assertEqual(result["phase"], "execution")
            self.assertEqual(result["signals"]["accepted_count"], 1)

    def test_failed_round_detects_refinement(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            result = detect(root, {"rounds": [{"id": "ROUND-A", "status": "failed"}]})

            self.assertEqual(result["phase"], "refinement")
            self.assertEqual(result["signals"]["failed_count"], 1)

    def test_continuous_success_detects_stabilization(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for index in range(1, 4):
                summary = root / "results" / f"ROUND-{index}" / "ROUND_SUMMARY.md"
                summary.parent.mkdir(parents=True, exist_ok=True)
                summary.write_text("# Round Summary\n\nGate passed.\n", encoding="utf-8")

            result = detect(
                root,
                {
                    "rounds": [
                        {"id": "ROUND-1", "status": "accepted"},
                        {"id": "ROUND-2", "status": "accepted"},
                        {"id": "ROUND-3", "status": "accepted"},
                        {"id": "ROUND-4", "status": "accepted"},
                        {"id": "ROUND-5", "status": "accepted"},
                    ]
                },
            )

            self.assertEqual(result["phase"], "stabilization")
            self.assertEqual(result["signals"]["accepted_count"], 5)
            self.assertEqual(result["signals"]["round_summaries_count"], 3)


if __name__ == "__main__":
    unittest.main()
