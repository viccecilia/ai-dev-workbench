from __future__ import annotations

import argparse
import json
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_QUEUE_PATH = ROOT / "workbench_execution_queue" / "queue.json"

READY_STATUS = "ready"
BLOCKED_STATUS = "blocked"
RUNNING_STATUS = "running"
ACCEPTED_STATUS = "accepted"
COMPLETED_STATUS = "completed"
FAILED_STATUS = "failed"
DEPENDENCY_DONE_STATUSES = {ACCEPTED_STATUS, COMPLETED_STATUS}
CURRENT_ROUND_DONE_STATUSES = {ACCEPTED_STATUS, COMPLETED_STATUS, FAILED_STATUS, BLOCKED_STATUS}


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _queue_path(path: str | Path | None = None) -> Path:
    return Path(path) if path is not None else DEFAULT_QUEUE_PATH


def _empty_queue() -> dict[str, Any]:
    return {
        "current_round": "",
        "policy": {
            "stop_on_failure": True,
            "require_verification": True,
            "require_acceptance": True,
        },
        "rounds": [],
    }


def _rounds(data: dict[str, Any]) -> list[dict[str, Any]]:
    rounds = data.setdefault("rounds", [])
    if not isinstance(rounds, list):
        data["rounds"] = []
        return data["rounds"]
    return rounds


def _round_id(round_item: dict[str, Any]) -> str:
    return str(round_item.get("id") or round_item.get("round_id") or round_item.get("name") or "")


def _dependencies(round_item: dict[str, Any]) -> list[str]:
    raw = round_item.get("depends_on", round_item.get("dependency", []))
    if raw is None or raw == "":
        return []
    if isinstance(raw, str):
        return [raw]
    if isinstance(raw, list):
        return [str(item) for item in raw if str(item).strip()]
    return [str(raw)]


def load_queue(path: str | Path | None = None) -> dict[str, Any]:
    queue_path = _queue_path(path)
    if not queue_path.exists():
        return _empty_queue()

    try:
        data = json.loads(queue_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid queue json: {queue_path}") from exc

    if not isinstance(data, dict):
        raise ValueError(f"Queue root must be an object: {queue_path}")

    data.setdefault("current_round", "")
    data.setdefault("policy", {})
    _rounds(data)
    return data


def save_queue(data: dict[str, Any], path: str | Path | None = None) -> Path:
    queue_path = _queue_path(path)
    queue_path.parent.mkdir(parents=True, exist_ok=True)
    queue_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return queue_path


def get_round_by_id(
    round_id: str,
    data: dict[str, Any] | None = None,
    path: str | Path | None = None,
) -> dict[str, Any] | None:
    queue = data if data is not None else load_queue(path)
    for round_item in _rounds(queue):
        if _round_id(round_item) == round_id:
            return round_item
    return None


def dependencies_satisfied(
    round_item_or_id: dict[str, Any] | str,
    data: dict[str, Any] | None = None,
    path: str | Path | None = None,
) -> bool:
    queue = data if data is not None else load_queue(path)
    round_item = (
        get_round_by_id(round_item_or_id, data=queue)
        if isinstance(round_item_or_id, str)
        else round_item_or_id
    )

    if not round_item:
        return False

    for dependency_id in _dependencies(round_item):
        dependency = get_round_by_id(dependency_id, data=queue)
        if not dependency:
            return False
        if str(dependency.get("status", "")).lower() not in DEPENDENCY_DONE_STATUSES:
            return False

    return True


def get_ready_rounds(
    data: dict[str, Any] | None = None,
    path: str | Path | None = None,
) -> list[dict[str, Any]]:
    queue = data if data is not None else load_queue(path)
    ready: list[dict[str, Any]] = []

    for round_item in _rounds(queue):
        if str(round_item.get("status", "")).lower() != READY_STATUS:
            continue
        if dependencies_satisfied(round_item, data=queue):
            ready.append(round_item)

    return ready


def unlock_dependents(
    round_id: str | None = None,
    data: dict[str, Any] | None = None,
    path: str | Path | None = None,
    save: bool = True,
) -> list[dict[str, Any]]:
    queue = data if data is not None else load_queue(path)
    unlocked: list[dict[str, Any]] = []

    for round_item in _rounds(queue):
        if str(round_item.get("status", "")).lower() != BLOCKED_STATUS:
            continue
        dependencies = _dependencies(round_item)
        if round_id and round_id not in dependencies:
            continue
        if not dependencies_satisfied(round_item, data=queue):
            continue

        round_item["status"] = READY_STATUS
        round_item["updated_at"] = now()
        unlocked.append(round_item)

    if save and unlocked:
        save_queue(queue, path)

    return unlocked


def mark_round_status(
    round_id: str,
    status: str,
    data: dict[str, Any] | None = None,
    path: str | Path | None = None,
    save: bool = True,
) -> dict[str, Any]:
    queue = data if data is not None else load_queue(path)
    round_item = get_round_by_id(round_id, data=queue)
    if not round_item:
        raise KeyError(f"Round not found: {round_id}")

    round_item["status"] = status
    round_item["updated_at"] = now()

    if status == RUNNING_STATUS:
        queue["current_round"] = round_id
    elif queue.get("current_round") == round_id and status in CURRENT_ROUND_DONE_STATUSES:
        queue["current_round"] = ""

    if status in {ACCEPTED_STATUS, COMPLETED_STATUS}:
        unlock_dependents(round_id=round_id, data=queue, save=False)

    if save:
        save_queue(queue, path)

    return round_item


def _cmd_list(path: str | Path | None) -> None:
    queue = load_queue(path)
    print(json.dumps(queue, ensure_ascii=False, indent=2))


def _cmd_ready(path: str | Path | None) -> None:
    queue = load_queue(path)
    print(json.dumps(get_ready_rounds(data=queue), ensure_ascii=False, indent=2))


def self_test() -> dict[str, Any]:
    with tempfile.TemporaryDirectory() as tmp:
        queue_path = Path(tmp) / "queue.json"
        data = {
            "current_round": "",
            "policy": {"stop_on_failure": True},
            "rounds": [
                {"id": "ROUND-A", "status": "ready", "depends_on": []},
                {"id": "ROUND-B", "status": "blocked", "depends_on": ["ROUND-A"]},
                {"id": "ROUND-C", "status": "ready", "depends_on": ["ROUND-A"]},
            ],
        }
        save_queue(data, queue_path)
        loaded = load_queue(queue_path)

        checks = {
            "load_queue": len(loaded["rounds"]) == 3,
            "ready_before_accept": [item["id"] for item in get_ready_rounds(data=loaded)] == ["ROUND-A"],
            "dependencies_before_accept": dependencies_satisfied("ROUND-B", data=loaded) is False,
        }

        mark_round_status("ROUND-A", "accepted", path=queue_path)
        loaded = load_queue(queue_path)
        checks.update(
            {
                "status_written": get_round_by_id("ROUND-A", data=loaded)["status"] == "accepted",
                "dependent_unlocked": get_round_by_id("ROUND-B", data=loaded)["status"] == "ready",
                "ready_after_accept": [item["id"] for item in get_ready_rounds(data=loaded)] == ["ROUND-B", "ROUND-C"],
            }
        )

        passed = all(checks.values())
        return {"status": "passed" if passed else "failed", "checks": checks}


def main() -> None:
    parser = argparse.ArgumentParser(description="Manage Workbench round queue state.")
    parser.add_argument("--queue-path", default=str(DEFAULT_QUEUE_PATH))
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--ready", action="store_true")
    parser.add_argument("--mark")
    parser.add_argument("--status")
    parser.add_argument("--unlock-dependents")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()

    if args.self_test:
        result = self_test()
        print(json.dumps(result, ensure_ascii=False, indent=2))
        raise SystemExit(0 if result["status"] == "passed" else 1)

    if args.list:
        _cmd_list(args.queue_path)
        return

    if args.ready:
        _cmd_ready(args.queue_path)
        return

    if args.mark:
        if not args.status:
            raise SystemExit("--status is required with --mark")
        item = mark_round_status(args.mark, args.status, path=args.queue_path)
        print(json.dumps(item, ensure_ascii=False, indent=2))
        return

    if args.unlock_dependents:
        unlocked = unlock_dependents(args.unlock_dependents, path=args.queue_path)
        print(json.dumps(unlocked, ensure_ascii=False, indent=2))
        return

    parser.print_help()


if __name__ == "__main__":
    main()
