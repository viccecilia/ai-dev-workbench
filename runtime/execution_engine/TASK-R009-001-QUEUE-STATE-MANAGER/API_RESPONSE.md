<write_to_file>
  <path>scripts/queue_state_manager.py</path>
  <content><![CDATA[
from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path


QUEUE_PATH = Path("runtime/task_queue/stateful_queue.json")


def now():
    return datetime.now().isoformat(timespec="seconds")


def load_queue():
    if not QUEUE_PATH.exists():
        return {"tasks": []}
    return json.loads(QUEUE_PATH.read_text(encoding="utf-8"))


def save_queue(data):
    QUEUE_PATH.parent.mkdir(parents=True, exist_ok=True)
    QUEUE_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def init_queue(tasks):
    data = {
        "tasks": [
            {"task": t, "status": "pending", "updated_at": now()}
            for t in tasks
        ]
    }
    save_queue(data)
    print("Queue initialized")


def get_next_task():
    data = load_queue()
    for t in data["tasks"]:
        if t["status"] == "pending":
            print(t["task"])
            return
    print("No pending task")


def update_status(task, status):
    data = load_queue()
    for t in data["tasks"]:
        if t["task"] == task:
            t["status"] = status
            t["updated_at"] = now()
            break
    save_queue(data)
    print(f"{task} -> {status}")


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("--init", nargs="*")
    parser.add_argument("--next", action="store_true")
    parser.add_argument("--start")
    parser.add_argument("--complete")
    parser.add_argument("--fail")
    parser.add_argument("--block")

    args = parser.parse_args()

    if args.init is not None:
        init_queue(args.init)

    elif args.next:
        get_next_task()

    elif args.start:
        update_status(args.start, "running")

    elif args.complete:
        update_status(args.complete, "completed")

    elif args.fail:
        update_status(args.fail, "failed")

    elif args.block:
        update_status(args.block, "blocked")


if __name__ == "__main__":
    main()
]]></content>
</write_to_file>