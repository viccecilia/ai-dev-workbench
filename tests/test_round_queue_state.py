from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.round_queue_state import (
    dependencies_satisfied,
    get_ready_rounds,
    get_round_by_id,
    load_queue,
    mark_round_status,
    save_queue,
    unlock_dependents,
)


def write_queue(path: Path) -> None:
    data = {
        "current_round": "",
        "policy": {"stop_on_failure": True},
        "rounds": [
            {"id": "ROUND-A", "status": "ready", "depends_on": []},
            {"id": "ROUND-B", "status": "blocked", "depends_on": ["ROUND-A"]},
            {"id": "ROUND-C", "status": "blocked", "depends_on": ["ROUND-B"]},
            {"id": "ROUND-D", "status": "accepted", "depends_on": []},
            {"id": "ROUND-E", "status": "ready", "depends_on": ["ROUND-D"]},
        ],
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


class RoundQueueStateTests(unittest.TestCase):
    def test_queue_read_ready_blocked_and_dependencies(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            queue_path = Path(tmp) / "workbench_execution_queue" / "queue.json"
            write_queue(queue_path)

            data = load_queue(queue_path)

            self.assertEqual(get_round_by_id("ROUND-A", data=data)["status"], "ready")
            self.assertEqual(get_round_by_id("ROUND-B", data=data)["status"], "blocked")
            self.assertEqual(get_round_by_id("ROUND-D", data=data)["status"], "accepted")
            self.assertTrue(dependencies_satisfied("ROUND-A", data=data))
            self.assertFalse(dependencies_satisfied("ROUND-B", data=data))
            self.assertTrue(dependencies_satisfied("ROUND-E", data=data))

            ready_ids = [item["id"] for item in get_ready_rounds(data=data)]
            self.assertEqual(ready_ids, ["ROUND-A", "ROUND-E"])

    def test_status_update_persists_and_unlocks_dependents(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            queue_path = Path(tmp) / "workbench_execution_queue" / "queue.json"
            write_queue(queue_path)

            mark_round_status("ROUND-A", "running", path=queue_path)
            data = load_queue(queue_path)
            self.assertEqual(data["current_round"], "ROUND-A")

            mark_round_status("ROUND-A", "accepted", path=queue_path)
            data = load_queue(queue_path)

            self.assertEqual(data["current_round"], "")
            self.assertEqual(get_round_by_id("ROUND-A", data=data)["status"], "accepted")
            self.assertEqual(get_round_by_id("ROUND-B", data=data)["status"], "ready")

            mark_round_status("ROUND-B", "completed", path=queue_path)
            data = load_queue(queue_path)

            self.assertEqual(get_round_by_id("ROUND-B", data=data)["status"], "completed")
            self.assertEqual(get_round_by_id("ROUND-C", data=data)["status"], "ready")

    def test_terminal_failure_clears_current_round(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            queue_path = Path(tmp) / "workbench_execution_queue" / "queue.json"
            write_queue(queue_path)

            mark_round_status("ROUND-A", "running", path=queue_path)
            mark_round_status("ROUND-A", "failed", path=queue_path)
            data = load_queue(queue_path)

            self.assertEqual(data["current_round"], "")
            self.assertEqual(get_round_by_id("ROUND-A", data=data)["status"], "failed")

    def test_terminal_blocked_clears_current_round(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            queue_path = Path(tmp) / "workbench_execution_queue" / "queue.json"
            write_queue(queue_path)

            mark_round_status("ROUND-A", "running", path=queue_path)
            mark_round_status("ROUND-A", "blocked", path=queue_path)
            data = load_queue(queue_path)

            self.assertEqual(data["current_round"], "")
            self.assertEqual(get_round_by_id("ROUND-A", data=data)["status"], "blocked")

    def test_unlock_dependents_without_matching_dependency_keeps_blocked(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            queue_path = Path(tmp) / "workbench_execution_queue" / "queue.json"
            write_queue(queue_path)
            data = load_queue(queue_path)

            unlocked = unlock_dependents("ROUND-D", data=data, path=queue_path, save=False)

            self.assertEqual(unlocked, [])
            self.assertEqual(get_round_by_id("ROUND-B", data=data)["status"], "blocked")

    def test_save_queue_writes_back(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            queue_path = Path(tmp) / "workbench_execution_queue" / "queue.json"
            data = load_queue(queue_path)
            data["rounds"].append({"id": "ROUND-Z", "status": "ready", "depends_on": []})

            save_queue(data, queue_path)

            loaded = load_queue(queue_path)
            self.assertEqual(get_round_by_id("ROUND-Z", data=loaded)["status"], "ready")


if __name__ == "__main__":
    unittest.main()
