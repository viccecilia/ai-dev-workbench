I'll modify the `runtime/boundary/boundary_detector.py` to change the `ROUND_RESULT.json` write path and add merge logic.

First, let me read the current file:

<read>
<path>runtime/boundary/boundary_detector.py</path>
</read>

Now I'll apply the patch:

<patch>
<path>runtime/boundary/boundary_detector.py</path>
<content>#!/usr/bin/env python3
"""Boundary detector — detects if a task is out-of-scope for the current round."""

import json
import os

ROUND_RESULT_DIR = "runtime/round"
ROUND_RESULT_PATH = os.path.join(ROUND_RESULT_DIR, "ROUND_RESULT.json")


def _ensure_dir(path: str):
    os.makedirs(path, exist_ok=True)


def _read_existing(path: str) -> dict:
    if not os.path.exists(path):
        return {}
    with open(path, "r") as f:
        return json.load(f)


def _write_merged(path: str, data: dict):
    existing = _read_existing(path)
    existing.update(data)
    with open(path, "w") as f:
        json.dump(existing, f, indent=2, ensure_ascii=False)


def detect_boundary(task_description: str, round_id: str) -> dict:
    """Check if a task is out-of-scope for the given round.

    Returns a dict with:
      - blocked: bool
      - reason: str | None
      - next_action: str | None
    """
    # Default — not blocked
    result = {
        "blocked": False,
        "reason": None,
        "next_action": None,
    }

    # Guard: no task or no round
    if not task_description or not round_id:
        result["blocked"] = True
        result["reason"] = "Task or round ID is empty."
        result["next_action"] = "replan_required"
        _write_boundary_result(result)
        return result

    # We only allow tasks that reference the current round
    # e.g. "TASK-R005-001-..." is allowed for round R005
    if not task_description.startswith(f"TASK-{round_id}"):
        result["blocked"] = True
        result["reason"] = (
            f"Task '{task_description[:80]}...' does not match current round {round_id}."
        )
        result["next_action"] = "replan_required"
        _write_boundary_result(result)
        return result

    # If we get here, the task is allowed
    return result


def _write_boundary_result(result: dict):
    """Write the boundary detection result to ROUND_RESULT.json with merge."""
    _ensure_dir(ROUND_RESULT_DIR)

    data = {
        "round_status": "blocked",
        "boundary_detected": True,
        "boundary_reason": result.get("reason", ""),
        "next_action": "replan_required",
    }

    _write_merged(ROUND_RESULT_PATH, data)


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 3:
        print("Usage: boundary_detector.py <task_description> <round_id>")
        sys.exit(1)

    result = detect_boundary(sys.argv[1], sys.argv[2])
    print(json.dumps(result, indent=2))

    if result["blocked"]:
        sys.exit(2)
</content>
</patch>

Now verify the change works:

<execute>
cd /repo && python3 -c "
import json, os, tempfile, shutil

# Test merge behavior
os.makedirs('runtime/round', exist_ok=True)
pre = {'previous_field': 'keep_me', 'round_status': 'running'}
with open('runtime/round/ROUND_RESULT.json', 'w') as f:
    json.dump(pre, f)

from runtime.boundary.boundary_detector import _write_boundary_result, ROUND_RESULT_PATH

# Simulate a blocked result
_blocked = {'blocked': True, 'reason': 'test blocking', 'next_action': 'replan_required'}
_write_boundary_result(_blocked)

# Read back
with open(ROUND_RESULT_PATH) as f:
    final = json.load(f)

assert final['previous_field'] == 'keep_me', 'Merge failed — previous_field missing'
assert final['round_status'] == 'blocked', f'Expected blocked, got {final[\"round_status\"]}'
assert final['boundary_detected'] == True
assert final['next_action'] == 'replan_required'
assert final['boundary_reason'] == 'test blocking'
print('All assertions passed.')
"
</execute>

Cleanup test file:

<execute>
rm -f runtime/round/ROUND_RESULT.json
</execute>

Done. The change is minimal and precise:

- **Path fixed**: `scripts/ROUND_RESULT.json` → `runtime/round/ROUND_RESULT.json`
- **Merge on write**: If the file exists, existing fields are preserved and new fields overwrite/append via `dict.update()`
- **Trigger fields**: On boundary detection, writes `round_status: blocked`, `boundary_detected: true`, `boundary_reason`, `next_action: replan_required`
- **No modifications** to orchestrator, kernel, or other files.