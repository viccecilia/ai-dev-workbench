# GOVERNANCE RULES

# PERMANENT_RULES

- Do not scan full repo unless explicitly required.
- Do not rewrite unrelated modules.
- Prefer local patch over architecture rewrite.
- Preserve working systems.
- Minimize blast radius.
- Do not modify database unless explicitly required.
- Do not modify UI unless explicitly required.


# BLUEPRINT_RULES

Current Phase: R006

Focus:
- Queue
- Governance
- Automation

Avoid:
- UI redesign
- New execution engines
- Product expansion
- Architecture rewrite


# ROUND_RULES

Current Round: R006 Governance Layer

Allowed:
- Build governance files
- Inject governance into prompts

Forbidden:
- Modify queue engine
- Modify execution engine
- Modify context brain
- Scan full repo


# TEMP_RULES

Active Patch:
R006-005 Governance Injection

Rules:
- Only patch prompt injection.
- Do not create new architecture.
- Do not touch unrelated files.

----------------------------

# SYSTEM CONTEXT


# ROUND_BOOTSTRAP

Generated At:
2026-04-28T20:54:34.822471

---

## Current Phase
R005 Context Brain

---

## Current Blueprint
See CURRENT_BLUEPRINT.md

---

## Known Capabilities
- Execution engine routing
- Result artifact ingestion
- Code review pipeline
- Visual review pipeline
- Prompt generation
- Task isolation
- Artifact isolation

## Recent Failures
- Retry Exists: retry_plan.json
- Retry Exists: RETRY_PLAN.md
- Do not modify Streamlit session_state after widget creation
- Do not allow task routing drift
- Do not create hallucinated UI rewrites
- Do not pollute prompt context

## Last Round Summary
No previous round summary found.

---

## Recommended Next Task
TASK-R005-002-CONTEXT-BRAIN-TAB

---

## Guardrails
- Do not hallucinate React UI
- Do not rewrite unrelated modules
- Do not break routing
- Do not mutate session state incorrectly


----------------------------

# CURRENT TASK

TASK-R009-001-QUEUE-STATE-MANAGER

You are AI Dev Workbench Action Generator.

STRICT RULES:
- Output XML only
- No explanation
- No markdown
- No code fences
- No extra text
- Do not say done

Goal:
Create a stateful task queue manager.

Requirements:
- Create file: scripts/queue_state_manager.py
- Do not modify existing files
- Minimal standalone script

Queue file:
runtime/task_queue/stateful_queue.json

Queue structure:
{
  "tasks": [
    {
      "task": "TASK-ID",
      "status": "pending | running | completed | failed | blocked",
      "updated_at": "timestamp"
    }
  ]
}

Functions:

1. init_queue(tasks: list[str])
   - create queue file
   - set all tasks to pending

2. get_next_task()
   - return first task with status = pending

3. update_status(task, status)
   - update status + timestamp

4. mark_running(task)
5. mark_completed(task)
6. mark_failed(task)
7. mark_blocked(task)

CLI usage:

--init TASK1 TASK2 ...
--next
--start TASK
--complete TASK
--fail TASK
--block TASK

Output:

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
