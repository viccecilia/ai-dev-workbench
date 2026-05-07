from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import ui.workbench_control_room as control_room


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def write_summary(root: Path, round_id: str, generated_at: str, changed_file: str) -> None:
    summary = root / "runtime" / "results" / round_id / "ROUND_SUMMARY.md"
    summary.parent.mkdir(parents=True, exist_ok=True)
    summary.write_text(
        f"""# Round Summary

Round: `{round_id}`

Generated At: `{generated_at}`

## What Changed

- {changed_file}

## Gate Evidence

- gate_status: `pass`
""",
        encoding="utf-8",
    )


class ControlRoomEvolutionTimelineTests(unittest.TestCase):
    def test_timeline_lists_multiple_rounds_in_order_with_strategy_and_status(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_json(
                root / "workbench_execution_queue" / "queue.json",
                {
                    "rounds": [
                        {
                            "round_id": "ROUND-AUTO-017",
                            "status": "accepted",
                            "path": "workbench_execution_queue/ROUND-AUTO-017",
                        },
                        {
                            "round_id": "ROUND-AUTO-018",
                            "status": "accepted",
                            "path": "workbench_execution_queue/ROUND-AUTO-018",
                        },
                    ]
                },
            )
            write_json(
                root / "workbench_execution_queue" / "ROUND-AUTO-017" / "ACTION_PACKAGE.json",
                {"strategy": "expansion", "actions": [{"action_type": "write_file"}]},
            )
            write_json(
                root / "workbench_execution_queue" / "ROUND-AUTO-018" / "ACTION_PACKAGE.json",
                {"strategy": "polish", "actions": [{"action_type": "append_file"}]},
            )
            write_summary(root, "ROUND-AUTO-017", "2026-05-04T10:00:00", "runtime/test_creation/a.txt")
            write_summary(root, "ROUND-AUTO-018", "2026-05-04T10:01:00", "runtime/test_creation/b.txt")

            with patch.object(control_room, "ROOT", root), patch.object(control_room, "RUNTIME", root / "runtime"), patch.object(control_room, "RESULTS", root / "runtime" / "results"), patch.object(control_room, "EXECUTION_QUEUE", root / "workbench_execution_queue" / "queue.json"):
                events = control_room.build_evolution_timeline(limit=10)

            self.assertEqual([event["round_id"] for event in events], ["ROUND-AUTO-017", "ROUND-AUTO-018"])
            self.assertEqual(events[0]["strategy"], "expansion")
            self.assertEqual(events[1]["strategy"], "polish")
            self.assertEqual(events[0]["status"], "accepted")
            self.assertEqual(events[1]["action_type"], "append_file")
            self.assertEqual(events[0]["description"], "runtime/test_creation/a.txt")


if __name__ == "__main__":
    unittest.main()
