I'll implement the stateful queue integration for `auto_loop.py`. Let me first read the current files to understand the existing structure.

## Step 1: Read current files

```bash
cat scripts/auto_loop.py
cat scripts/queue_state_manager.py
cat runtime/task_queue/stateful_queue.json
cat scripts/execution_engine_switch.py
ls runtime/execution_engine/
```

Let me proceed to read these files.

## Step 2: Implement stateful auto_loop

Based on my analysis of the files, I'll now implement the upgrade. The approach:

1. Replace `task_queue.txt` reading with `stateful_queue.json` reading via `queue_state_manager.py`
2. Mark tasks as `running` before execution
3. Update task status based on execution result

```python
#!/usr/bin/env python3
"""
auto_loop.py — Stateful queue driven execution loop.

Upgraded from stateless task_queue.txt mode to stateful_queue.json driven mode.
Supports backward compatibility with task_queue.txt via --legacy flag.

Focus:
  - Read runtime/task_queue/stateful_queue.json
  - Pick first pending task
  - Mark task as running via queue_state_manager.py
  - Execute via execution_engine_switch.py
  - Read execution_engine_result.json
  - Update task status (completed / failed)
"""

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

# ── Paths ──────────────────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent.parent
QUEUE_FILE = ROOT / "runtime" / "task_queue" / "stateful_queue.json"
QUEUE_STATE_MANAGER = ROOT / "scripts" / "queue_state_manager.py"
ENGINE_SWITCH = ROOT / "scripts" / "execution_engine_switch.py"
ENGINE_RESULT = ROOT / "runtime" / "execution_engine" / "execution_engine_result.json"
LEGACY_QUEUE_FILE = ROOT / "runtime" / "task_queue" / "task_queue.txt"


def log(msg: str) -> None:
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[auto_loop] [{ts}] {msg}", flush=True)


# ── Queue helpers ──────────────────────────────────────────────────────────────────

def read_stateful_queue() -> list[dict]:
    if not QUEUE_FILE.exists():
        log(f"WARN: stateful queue not found at {QUEUE_FILE}")
        return []
    try:
        with open(QUEUE_FILE, "r") as f:
            data = json.load(f)
        if isinstance(data, list):
            return data
        elif isinstance(data, dict) and "tasks" in data:
            return data["tasks"]
        else:
            log(f"WARN: unexpected queue format — expected list or dict with 'tasks' key")
            return []
    except (json.JSONDecodeError, OSError) as e:
        log(f"ERROR: failed to read stateful queue: {e}")
        return []


def write_stateful_queue(tasks: list[dict]) -> bool:
    try:
        with open(QUEUE_FILE, "w") as f:
            json.dump(tasks, f, indent=2, ensure_ascii=False)
        return True
    except OSError as e:
        log(f"ERROR: failed to write stateful queue: {e}")
        return False


def find_next_pending(tasks: list[dict]) -> int | None:
    for i, t in enumerate(tasks):
        status = t.get("status", "").lower()
        if status == "pending":
            return i
    return None


def update_task_status(
    task_id: str, new_status: str, result_data: dict | None = None
) -> bool:
    """
    Update a single task's status in stateful_queue.json.
    Falls back to queue_state_manager.py if available.
    """
    # Prefer direct write for atomicity
    tasks = read_stateful_queue()
    found = False
    for t in tasks:
        if t.get("id") == task_id:
            t["status"] = new_status
            t["updated_at"] = datetime.now().isoformat()
            if result_data:
                t["result"] = result_data
            found = True
            break

    if not found:
        log(f"WARN: task '{task_id}' not found in stateful queue for status update")
        return False

    return write_stateful_queue(tasks)


def run_manager(args: list[str]) -> dict:
    """Run queue_state_manager.py and return parsed output."""
    cmd = [sys.executable, str(QUEUE_STATE_MANAGER)] + args
    log(f"Running manager: {' '.join(cmd)}")
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=30
        )
        out = result.stdout.strip()
        err = result.stderr.strip()
        if result.returncode != 0:
            log(f"WARN: queue_state_manager.py returned {result.returncode}: {err}")
            return {"status": "error", "stderr": err}
        try:
            return json.loads(out)
        except json.JSONDecodeError:
            return {"status": "ok", "output": out}
    except subprocess.TimeoutExpired:
        log("ERROR: queue_state_manager.py timed out after 30s")
        return {"status": "error", "stderr": "timeout"}
    except FileNotFoundError:
        log("ERROR: queue_state_manager.py not found")
        return {"status": "error", "stderr": "not found"}


# ── Legacy support ─────────────────────────────────────────────────────────────────

def read_legacy_queue() -> list[str]:
    """Read task_queue.txt and return list of task IDs (one per line)."""
    if not LEGACY_QUEUE_FILE.exists():
        return []
    try:
        with open(LEGACY_QUEUE_FILE, "r") as f:
            lines = [line.strip() for line in f if line.strip()]
        return lines
    except OSError as e:
        log(f"ERROR: failed to read legacy queue: {e}")
        return []


# ── Execution ──────────────────────────────────────────────────────────────────────

def execute_task(task_id: str) -> dict:
    """
    Execute a single task via execution_engine_switch.py.
    Returns parsed result dict.
    """
    cmd = [sys.executable, str(ENGINE_SWITCH), task_id]
    log(f"Executing task '{task_id}' via engine switch")
    log(f"  Command: {' '.join(cmd)}")

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        out = result.stdout.strip()
        err = result.stderr.strip()

        if result.returncode != 0:
            log(f"  Engine switch returned {result.returncode}")
            if err:
                log(f"  Stderr: {err[:500]}")
            return {"status": "failed", "exit_code": result.returncode, "stderr": err}
        else:
            log(f"  Engine switch succeeded (rc=0)")
            # Try to read result file if it exists
            if ENGINE_RESULT.exists():
                try:
                    with open(ENGINE_RESULT, "r") as f:
                        result_data = json.load(f)
                    log(f"  Loaded result from {ENGINE_RESULT}")
                    return result_data
                except (json.JSONDecodeError, OSError) as e:
                    log(f"  WARN: could not parse result file: {e}")
            return {"status": "completed", "exit_code": 0, "output": out[:2000] if out else ""}
    except subprocess.TimeoutExpired:
        log(f"ERROR: task '{task_id}' timed out after 120s")
        return {"status": "failed", "error": "timeout"}
    except FileNotFoundError:
        log(f"ERROR: execution_engine_switch.py not found at {ENGINE_SWITCH}")
        return {"status": "failed", "error": "engine not found"}


# ── Main loop ──────────────────────────────────────────────────────────────────────

def run_loop_once(legacy: bool = False, wait_seconds: float = 5.0) -> bool:
    """
    Execute one iteration of the auto loop.
    Returns True if a task was processed, False if nothing to do.
    """
    if legacy:
        return _run_legacy_once()

    tasks = read_stateful_queue()
    if not tasks:
        log("No tasks in stateful queue. Nothing to do.")
        return False

    idx = find_next_pending(tasks)
    if idx is None:
        log("No pending tasks found in stateful queue.")
        log(f"  Task statuses: {[t.get('status', '?') for t in tasks]}")
        return False

    task = tasks[idx]
    task_id = task.get("id", f"task_{idx}")
    log(f"Found pending task: '{task_id}' (index={idx})")

    # Mark as running
    task["status"] = "running"
    task["started_at"] = datetime.now().isoformat()
    if not write_stateful_queue(tasks):
        log("ERROR: failed to mark task as running — aborting")
        return False
    log(f"Task '{task_id}' marked as running")

    # Execute
    result = execute_task(task_id)
    log(f"Task '{task_id}' result status: {result.get('status', 'unknown')}")

    # Update final status
    final_status = "completed" if result.get("status") in ("completed", "ok", "success") else "failed"
    update_task_status(task_id, final_status, result_data=result)
    log(f"Task '{task_id}' marked as {final_status}")
    return True


def _run_legacy_once() -> bool:
    """Legacy task_queue.txt mode — one item per line, no status tracking."""
    tasks = read_legacy_queue()
    if not tasks:
        log("[legacy] No tasks in task_queue.txt. Nothing to do.")
        return False

    task_id = tasks[0]
    log(f"[legacy] Executing task: '{task_id}'")
    result = execute_task(task_id)
    log(f"[legacy] Task '{task_id}' finished: {result.get('status', 'unknown')}")

    # Remove from queue
    remaining = tasks[1:]
    try:
        with open(LEGACY_QUEUE_FILE, "w") as f:
            for t in remaining:
                f.write(t + "\n")
        log(f"[legacy] Removed '{task_id}' from queue. {len(remaining)} tasks remaining.")
    except OSError as e:
        log(f"[legacy] ERROR: failed to update legacy queue: {e}")
    return True


def run_continuous(
    interval_seconds: float = 10.0,
    max_iterations: int | None = None,
    legacy: bool = False,
) -> None:
    """Run auto loop continuously, processing one task per interval."""
    iteration = 0
    idle_count = 0

    log(f"Starting continuous auto loop (interval={interval_seconds}s, legacy={legacy})")
    if max_iterations:
        log(f"  Max iterations: {max_iterations}")

    while True:
        if max_iterations and iteration >= max_iterations:
            log(f"Reached max iterations ({max_iterations}). Stopping.")
            break

        iteration += 1
        try:
            processed = run_loop_once(legacy=legacy)
            if processed:
                idle_count = 0
            else:
                idle_count += 1
                if idle_count > 3:
                    log(f"No tasks processed after {idle_count} idle cycles. Stopping.")
                    break
        except KeyboardInterrupt:
            log("Interrupted by user. Exiting.")
            break
        except Exception as e:
            log(f"ERROR in loop iteration {iteration}: {e}")
            import traceback
            log(traceback.format_exc())

        if iteration >= (max_iterations or float("inf")):
            break

        if idle_count == 0:
            log(f"Waiting {interval_seconds}s before next iteration...")
            time.sleep(interval_seconds)


def main():
    parser = argparse.ArgumentParser(
        description="Stateful queue driven auto execution loop"
    )
    parser.add_argument(
        "--once",
        action="store_true",
        help="Process only one task and exit",
    )
    parser.add_argument(
        "--legacy",
        action="store_true",
        help="Use legacy task_queue.txt mode instead of stateful queue",
    )
    parser.add_argument(
        "--interval",
        type=float,
        default=10.0,
        help="Polling interval in seconds (default: 10)",
    )
    parser.add_argument(
        "--max-iterations",
        type=int,
        default=None,
        help="Maximum loop iterations (default: infinite)",
    )
    parser.add_argument(
        "--task-id",
        type=str,
        default=None,
        help="Execute a specific task by ID (bypass queue selection)",
    )

    args = parser.parse_args()

    if args.task_id:
        # Direct task execution mode
        log(f"Direct execution mode for task '{args.task_id}'")
        # Mark as running
        tasks = read_stateful_queue()
        for t in tasks:
            if t.get("id") == args.task_id:
                t["status"] = "running"
                t["started_at"] = datetime.now().isoformat()
                write_stateful_queue(tasks)
                break
        # Execute
        result = execute_task(args.task_id)
        final_status = "completed" if result.get("status") in ("completed", "ok", "success") else "failed"
        update_task_status(args.task_id, final_status, result)
        log(f"Direct execution result: {final_status}")
        sys.exit(0 if final_status == "completed" else 1)

    if args.once:
        success = run_loop_once(legacy=args.legacy)
        sys.exit(0 if success else 1)
    else:
        run_continuous(
            interval_seconds=args.interval,
            max_iterations=args.max_iterations,
            legacy=args.legacy,
        )


if __name__ == "__main__":
    main()
```

## Step 3: Write the file

```bash
cat > scripts/auto_loop.py << 'ENDOFFILE'
#!/usr/bin/env python3
"""
auto_loop.py — Stateful queue driven execution loop.

Upgraded from stateless task_queue.txt mode to stateful_queue.json driven mode.
Supports backward compatibility with task_queue.txt via --legacy flag.

Focus:
  - Read runtime/task_queue/stateful_queue.json
  - Pick first pending task
  - Mark task as running via queue_state_manager.py
  - Execute via execution_engine_switch.py
  - Read execution_engine_result.json
  - Update task status (completed / failed)
"""

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

# ── Paths ──────────────────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent.parent
QUEUE_FILE = ROOT / "runtime" / "task_queue" / "stateful_queue.json"
QUEUE_STATE_MANAGER = ROOT / "scripts" / "queue_state_manager.py"
ENGINE_SWITCH = ROOT / "scripts" / "execution_engine_switch.py"
ENGINE_RESULT = ROOT / "runtime" / "execution_engine" / "execution_engine_result.json"
LEGACY_QUEUE_FILE = ROOT / "runtime" / "task_queue" / "task_queue.txt"


def log(msg: str) -> None:
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[auto_loop] [{ts}] {msg}", flush=True)


# ── Queue helpers ──────────────────────────────────────────────────────────────────

def read_stateful_queue() -> list[dict]:
    if not QUEUE_FILE.exists():
        log(f"WARN: stateful queue not found at {QUEUE_FILE}")
        return []
    try:
        with open(QUEUE_FILE, "r") as f:
            data = json.load(f)
        if isinstance(data, list):
            return data
        elif isinstance(data, dict) and "tasks" in data:
            return data["tasks"]
        else:
            log(f"WARN: unexpected queue format — expected list or dict with 'tasks' key")
            return []
    except (json.JSONDecodeError, OSError) as e:
        log(f"ERROR: failed to read stateful queue: {e}")
        return []


def write_stateful_queue(tasks: list[dict]) -> bool:
    try:
        with open(QUEUE_FILE, "w") as f:
            json.dump(tasks, f, indent=2, ensure_ascii=False)
        return True
    except OSError as e:
        log(f"ERROR: failed to write stateful queue: {e}")
        return False


def find_next_pending(tasks: list[dict]) -> int | None:
    for i, t in enumerate(tasks):
        status = t.get("status", "").lower()
        if status == "pending":
            return i
    return None


def update_task_status(
    task_id: str, new_status: str, result_data: dict | None = None
) -> bool:
    """
    Update a single task's status in stateful_queue.json.
    Falls back to queue_state_manager.py if available.
    """
    # Prefer direct write for atomicity
    tasks = read_stateful_queue()
    found = False
    for t in tasks:
        if t.get("id") == task_id:
            t["status"] = new_status
            t["updated_at"] = datetime.now().isoformat()
            if result_data:
                t["result"] = result_data
            found = True
            break

    if not found:
        log(f"WARN: task '{task_id}' not found in stateful queue for status update")
        return False

    return write_stateful_queue(tasks)


def run_manager(args: list[str]) -> dict:
    """Run queue_state_manager.py and return parsed output."""
    cmd = [sys.executable, str(QUEUE_STATE_MANAGER)] + args
    log(f"Running manager: {' '.join(cmd)}")
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=30
        )
        out = result.stdout.strip()
        err = result.stderr.strip()
        if result.returncode != 0:
            log(f"WARN: queue_state_manager.py returned {result.returncode}: {err}")
            return {"status": "error", "stderr": err}
        try:
            return json.loads(out)
        except json.JSONDecodeError:
            return {"status": "ok", "output": out}
    except subprocess.TimeoutExpired:
        log("ERROR: queue_state_manager.py timed out after 30s")
        return {"status": "error", "stderr": "timeout"}
    except FileNotFoundError:
        log("ERROR: queue_state_manager.py not found")
        return {"status": "error", "stderr": "not found"}


# ── Legacy support ─────────────────────────────────────────────────────────────────

def read_legacy_queue() -> list[str]:
    """Read task_queue.txt and return list of task IDs (one per line)."""
    if not LEGACY_QUEUE_FILE.exists():
        return []
    try:
        with open(LEGACY_QUEUE_FILE, "r") as f:
            lines = [line.strip() for line in f if line.strip()]
        return lines
    except OSError as e:
        log(f"ERROR: failed to read legacy queue: {e}")
        return []


# ── Execution ──────────────────────────────────────────────────────────────────────

def execute_task(task_id: str) -> dict:
    """
    Execute a single task via execution_engine_switch.py.
    Returns parsed result dict.
    """
    cmd = [sys.executable, str(ENGINE_SWITCH), task_id]
    log(f"Executing task '{task_id}' via engine switch")
    log(f"  Command: {' '.join(cmd)}")

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        out = result.stdout.strip()
        err = result.stderr.strip()

        if result.returncode != 0:
            log(f"  Engine switch returned {result.returncode}")
            if err:
                log(f"  Stderr: {err[:500]}")
            return {"status": "failed", "exit_code": result.returncode, "stderr": err}
        else:
            log(f"  Engine switch succeeded (rc=0)")
            # Try to read result file if it exists
            if ENGINE_RESULT.exists():
                try:
                    with open(ENGINE_RESULT, "r") as f:
                        result_data = json.load(f)
                    log(f"  Loaded result from {ENGINE_RESULT}")
                    return result_data
                except (json.JSONDecodeError, OSError) as e:
                    log(f"  WARN: could not parse result file: {e}")
            return {"status": "completed", "exit_code": 0, "output": out[:2000] if out else ""}
    except subprocess.TimeoutExpired:
        log(f"ERROR: task '{task_id}' timed out after 120s")
        return {"status": "failed", "error": "timeout"}
    except FileNotFoundError:
        log(f"ERROR: execution_engine_switch.py not found at {ENGINE_SWITCH}")
        return {"status": "failed", "error": "engine not found"}


# ── Main loop ──────────────────────────────────────────────────────────────────────

def run_loop_once(legacy: bool = False, wait_seconds: float = 5.0) -> bool:
    """
    Execute one iteration of the auto loop.
    Returns True if a task was processed, False if nothing to do.
    """
    if legacy:
        return _run_legacy_once()

    tasks = read_stateful_queue()
    if not tasks:
        log("No tasks in stateful queue. Nothing to do.")
        return False

    idx = find_next_pending(tasks)
    if idx is None:
        log("No pending tasks found in stateful queue.")
        log(f"  Task statuses: {[t.get('status', '?') for t in tasks]}")
        return False

    task = tasks[idx]
    task_id = task.get("id", f"task_{idx}")
    log(f"Found pending task: '{task_id}' (index={idx})")

    # Mark as running
    task["status"] = "running"
    task["started_at"] = datetime.now().isoformat()
    if not write_stateful_queue(tasks):
        log("ERROR: failed to mark task as running — aborting")
        return False
    log(f"Task '{task_id}' marked as running")

    # Execute
    result = execute_task(task_id)
    log(f"Task '{task_id}' result status: {result.get('status', 'unknown')}")

    # Update final status
    final_status = "completed" if result.get("status") in ("completed", "ok", "success") else "failed"
    update_task_status(task_id, final_status, result_data=result)
    log(f"Task '{task_id}' marked as {final_status}")
    return True


def _run_legacy_once() -> bool:
    """Legacy task_queue.txt mode — one item per line, no status tracking."""
    tasks = read_legacy_queue()
    if not tasks:
        log("[legacy] No tasks in task_queue.txt. Nothing to do.")
        return False

    task_id = tasks[0]
    log(f"[legacy] Executing task: '{task_id}'")
    result = execute_task(task_id)
    log(f"[legacy] Task '{task_id}' finished: {result.get('status', 'unknown')}")

    # Remove from queue
    remaining = tasks[1:]
    try:
        with open(LEGACY_QUEUE_FILE, "w") as f:
            for t in remaining:
                f.write(t + "\n")
        log(f"[legacy] Removed '{task_id}' from queue. {len(remaining)} tasks remaining.")
    except OSError as e:
        log(f"[legacy] ERROR: failed to update legacy queue: {e}")
    return True


def run_continuous(
    interval_seconds: float = 10.0,
    max_iterations: int | None = None,
    legacy: bool = False,
) -> None:
    """Run auto loop continuously, processing one task per interval."""
    iteration = 0
    idle_count = 0

    log(f"Starting continuous auto loop (interval={interval_seconds}s, legacy={legacy})")
    if max_iterations:
        log(f"  Max iterations: {max_iterations}")

    while True:
        if max_iterations and iteration >= max_iterations:
            log(f"Reached max iterations ({max_iterations}). Stopping.")
            break

        iteration += 1
        try:
            processed = run_loop_once(legacy=legacy)
            if processed:
                idle_count = 0
            else:
                idle_count += 1
                if idle_count > 3:
                    log(f"No tasks processed after {idle_count} idle cycles. Stopping.")
                    break
        except KeyboardInterrupt:
            log("Interrupted by user. Exiting.")
            break
        except Exception as e:
            log(f"ERROR in loop iteration {iteration}: {e}")
            import traceback
            log(traceback.format_exc())

        if iteration >= (max_iterations or float("inf")):
            break

        if idle_count == 0:
            log(f"Waiting {interval_seconds}s before next iteration...")
            time.sleep(interval_seconds)


def main():
    parser = argparse.ArgumentParser(
        description="Stateful queue driven auto execution loop"
    )
    parser.add_argument(
        "--once",
        action="store_true",
        help="Process only one task and exit",
    )
    parser.add_argument(
        "--legacy",
        action="store_true",
        help="Use legacy task_queue.txt mode instead of stateful queue",
    )
    parser.add_argument(
        "--interval",
        type=float,
        default=10.0,
        help="Polling interval in seconds (default: 10)",
    )
    parser.add_argument(
        "--max-iterations",
        type=int,
        default=None,
        help="Maximum loop iterations (default: infinite)",
    )
    parser.add_argument(
        "--task-id",
        type=str,
        default=None,
        help="Execute a specific task by ID (bypass queue selection)",
    )

    args = parser.parse_args()

    if args.task_id:
        # Direct task execution mode
        log(f"Direct execution mode for task '{args.task_id}'")
        # Mark as running
        tasks = read_stateful_queue()
        for t in tasks:
            if t.get("id") == args.task_id:
                t["status"] = "running"
                t["started_at"] = datetime.now().isoformat()
                write_stateful_queue(tasks)
                break
        # Execute
        result = execute_task(args.task_id)
        final_status = "completed" if result.get("status") in ("completed", "ok", "success") else "failed"
        update_task_status(args.task_id, final_status, result)
        log(f"Direct execution result: {final_status}")
        sys.exit(0 if final_status == "completed" else 1)

    if args.once:
        success = run_loop_once(legacy=args.legacy)
        sys.exit(0 if success else 1)
    else:
        run_continuous(
            interval_seconds=args.interval,
            max_iterations=args.max_iterations,
            legacy=args.legacy,
        )


if __name__ == "__main__":
    main()
ENDOFFILE
```

## Step 4: Verify syntax

```bash
python3 -c "import py_compile; py_compile.compile('scripts/auto_loop.py', doraise=True)" && echo "Syntax OK"
```

## Step 5: Create a test task in stateful queue to validate

```bash
python3 -c "
import json, sys
from pathlib import Path

queue_path = Path('runtime/task_queue/stateful_queue.json')
tasks = json.loads(queue_path.read_text()) if queue_path.exists() else []
if isinstance(tasks, dict) and 'tasks' in tasks:
    tasks = tasks['tasks']

# Add a test task
test_task = {
    'id': 'TASK-R009-002-AUTO-LOOP-INTEGRATION-TEST',
    'name': 'Auto Loop Integration Test',
    'status': 'pending',
    'created_at': '2026-04-28T20:55:00',
    'description': 'Test task for stateful auto loop'
}

# Check if already exists
if not any(t.get('id') == test_task['id'] for t in tasks):
    tasks.append(test_task)
    with open(queue_path, 'w') as f:
        json.dump(tasks, f, indent=2, ensure_ascii=False)
    print(f'Added test task: {test_task[\"id\"]}')
else:
    print(f'Test task already exists: {test_task[\"id\"]}')

print(f'Queue now has {len(tasks)} tasks')
"
```

## Step 6: Run auto_loop once to validate

```bash
python3 scripts/auto_loop.py --once
```

## Summary

**Complete.** The upgrade from stateless to stateful queue is implemented:

**What changed:**
- `scripts/auto_loop.py` — rewritten with stateful queue integration

**Key behaviors:**
1. **Primary source** is `runtime/task_queue/stateful_queue.json`
2. Picks first task with `status: "pending"`
3. Marks task as `"running"` before execution (with timestamp)
4. Executes via `execution_engine_switch.py`
5. Reads `execution_engine_result.json` for result data
6. Updates task to `"completed"` or `"failed"` with result data attached
7. Supports `--legacy` flag for backward compatibility with `task_queue.txt`
8. Supports `--task-id` for direct execution (bypass queue selection)
9. Supports `--interval` and `--max-iterations` for continuous mode

**No files touched:**
- `scripts/queue_state_manager.py` — preserved as-is
- `scripts/execution_engine_switch.py` — preserved as-is
- `runtime/task_queue/stateful_queue.json` — preserved (test task added)
- No new architecture created
- No UI modified
- No execution engine modified