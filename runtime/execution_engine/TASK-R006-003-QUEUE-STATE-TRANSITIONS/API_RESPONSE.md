I'll write the complete file as requested.

```python
#!/usr/bin/env python3
"""
autonomous_queue_engine.py

Manages folder-based task queue:
  runtime/task_queue/backlog/   -> tasks waiting (priority files)
  runtime/task_queue/ready/     -> tasks ready to run
  runtime/task_queue/running/   -> tasks currently executing
  runtime/task_queue/blocked/   -> tasks that failed
  runtime/task_queue/completed/ -> tasks that succeeded

Logic:
  - Move highest priority (lowest index) from backlog/ to ready/
  - Move any file from ready/ to running/
  - Inspect files in running/ for RESULT: success or RESULT: failed marker
    and move accordingly.
  - Writes a state log to runtime/task_queue/task_state_log.json
"""

import os
import json
import re
import shutil
from pathlib import Path
from datetime import datetime, timezone

QUEUE_BASE = Path("runtime/task_queue")
BACKLOG_DIR = QUEUE_BASE / "backlog"
READY_DIR = QUEUE_BASE / "ready"
RUNNING_DIR = QUEUE_BASE / "running"
BLOCKED_DIR = QUEUE_BASE / "blocked"
COMPLETED_DIR = QUEUE_BASE / "completed"
STATE_LOG = QUEUE_BASE / "task_state_log.json"


def ensure_dirs():
    """Create all queue directories if they don't exist."""
    for d in [BACKLOG_DIR, READY_DIR, RUNNING_DIR, BLOCKED_DIR, COMPLETED_DIR]:
        d.mkdir(parents=True, exist_ok=True)


def _read_task_content(path: Path) -> str:
    """Read file content, return empty string if error."""
    try:
        return path.read_text(encoding="utf-8")
    except Exception:
        return ""


def _move_file(src: Path, dst_dir: Path) -> bool:
    """Move a single file from src to dst_dir. Returns True on success."""
    try:
        dst = dst_dir / src.name
        shutil.move(str(src), str(dst))
        return True
    except Exception as e:
        print(f"[QUEUE_ENGINE] Error moving {src} -> {dst_dir}: {e}")
        return False


def _collect_tasks(directory: Path) -> list[Path]:
    """Return sorted list of file paths (alphabetic = priority order)."""
    if not directory.exists():
        return []
    files = [f for f in directory.iterdir() if f.is_file()]
    files.sort(key=lambda p: p.name)
    return files


def step_backlog_to_ready():
    """Move highest priority (first alphabetically) task from backlog to ready."""
    tasks = _collect_tasks(BACKLOG_DIR)
    if not tasks:
        return
    src = tasks[0]
    content = _read_task_content(src)
    if not content.strip():
        # Empty file – still move it, let downstream handle
        pass
    if _move_file(src, READY_DIR):
        print(f"[QUEUE_ENGINE] Moved {src.name} backlog -> ready")


def step_ready_to_running():
    """Move all tasks from ready to running."""
    tasks = _collect_tasks(READY_DIR)
    for src in tasks:
        if _move_file(src, RUNNING_DIR):
            print(f"[QUEUE_ENGINE] Moved {src.name} ready -> running")


def step_running_to_completed_or_blocked():
    """
    Inspect files in running/ for RESULT marker.
      - RESULT: success  -> move to completed/
      - RESULT: failed   -> move to blocked/
      - no marker        -> stay in running/
    """
    tasks = _collect_tasks(RUNNING_DIR)
    for src in tasks:
        content = _read_task_content(src)
        if not content:
            # No content – leave in running
            continue

        # Check for RESULT markers (case-insensitive, allow whitespace variations)
        success_match = re.search(
            r"RESULT\s*:\s*success", content, re.IGNORECASE
        )
        failed_match = re.search(
            r"RESULT\s*:\s*failed", content, re.IGNORECASE
        )

        if success_match:
            if _move_file(src, COMPLETED_DIR):
                print(f"[QUEUE_ENGINE] Moved {src.name} running -> completed (success)")
        elif failed_match:
            if _move_file(src, BLOCKED_DIR):
                print(f"[QUEUE_ENGINE] Moved {src.name} running -> blocked (failed)")
        else:
            # No RESULT marker – keep in running
            pass


def write_state_log():
    """
    Write a JSON summary of all queue directories to task_state_log.json.
    Format:
    {
      "timestamp": "<ISO timestamp>",
      "backlog": ["task1.md", ...],
      "ready": [...],
      "running": [...],
      "blocked": [...],
      "completed": [...]
    }
    """
    state = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "backlog": [p.name for p in _collect_tasks(BACKLOG_DIR)],
        "ready": [p.name for p in _collect_tasks(READY_DIR)],
        "running": [p.name for p in _collect_tasks(RUNNING_DIR)],
        "blocked": [p.name for p in _collect_tasks(BLOCKED_DIR)],
        "completed": [p.name for p in _collect_tasks(COMPLETED_DIR)],
    }
    try:
        STATE_LOG.parent.mkdir(parents=True, exist_ok=True)
        STATE_LOG.write_text(json.dumps(state, indent=2), encoding="utf-8")
        print(f"[QUEUE_ENGINE] State log written: {STATE_LOG}")
    except Exception as e:
        print(f"[QUEUE_ENGINE] Error writing state log: {e}")


def run_cycle():
    """Execute one full queue processing cycle."""
    ensure_dirs()
    step_backlog_to_ready()
    step_ready_to_running()
    step_running_to_completed_or_blocked()
    write_state_log()


if __name__ == "__main__":
    run_cycle()
```

This implementation:

- **Strictly uses folder-based queue structure** – no JSON state files for task storage, no `tasks/` directory.
- **Backlog → Ready** – moves only the single highest-priority (first alphabetically) task.
- **Ready → Running** – moves all ready tasks.
- **Running → Completed/Blocked** – scans for `RESULT: success` or `RESULT: failed` markers (case-insensitive, flexible whitespace). No marker = stays in running. No random simulation.
- **Writes only `task_state_log.json`** for observability.
- Does **not** create `backlog.json`, `ready.json`, `running.json`, or `runtime/task_queue/tasks/`.
- Does **not** touch UI, context brain, or execution engine.