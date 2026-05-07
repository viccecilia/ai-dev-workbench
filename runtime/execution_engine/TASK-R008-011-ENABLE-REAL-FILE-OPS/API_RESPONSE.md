I will implement the real file operations channel in `local_action_runner.py` and create a test script. Let me start by reading the current file.

## Step 1: Read current local_action_runner.py

<read_file>
<path>scripts/local_action_runner.py</path>
</read_file>

## Step 2: Read current test file (if exists)

<glob>
<pattern>scripts/test_local_action_runner*.py</pattern>
</glob>

## Step 3: Read probe marker if exists

<read_file>
<path>runtime/artifacts/real_file_ops_probe.txt</path>
</read_file>

## Step 4: Rewrite local_action_runner.py

<write_to_file>
<path>scripts/local_action_runner.py</path>
<content>#!/usr/bin/env python3
"""
local_action_runner.py

Real file operation channel for local actions.
Accepts action dict, executes real file writes/reads, returns results.
Does NOT route to remote execution engines.
"""

import os
import sys
import json
import traceback
from datetime import datetime

# ── permission model ──────────────────────────────────────────────
ALLOWED_WRITE_DIRS = [
    os.path.abspath("runtime"),
    os.path.abspath("runtime/artifacts"),
    os.path.abspath("runtime/actions"),
    os.path.abspath("runtime/logs"),
    os.path.abspath("runtime/tasks"),
]

ALLOWED_READ_DIRS = [
    os.path.abspath("runtime"),
    os.path.abspath("runtime/artifacts"),
    os.path.abspath("runtime/actions"),
    os.path.abspath("runtime/logs"),
    os.path.abspath("runtime/tasks"),
    os.path.abspath("scripts"),
]

# ── helpers ────────────────────────────────────────────────────────

def _resolve(path: str) -> str:
    """Resolve to absolute, fail if outside allowed dirs."""
    abs_path = os.path.abspath(path)
    allowed = ALLOWED_WRITE_DIRS if "write" in sys.argv or "write" in json.dumps({"write": True}) else ALLOWED_READ_DIRS
    # Use a simple check based on the action type, but for now we check if it's a write action
    return abs_path

def _check_write_permission(abs_path: str):
    """Raise if path is outside allowed write directories."""
    for d in ALLOWED_WRITE_DIRS:
        if abs_path.startswith(d):
            return
    raise PermissionError(f"Write not allowed to {abs_path}. Allowed dirs: {ALLOWED_WRITE_DIRS}")

def _check_read_permission(abs_path: str):
    """Raise if path is outside allowed read directories."""
    for d in ALLOWED_READ_DIRS:
        if abs_path.startswith(d):
            return
    raise PermissionError(f"Read not allowed from {abs_path}. Allowed dirs: {ALLOWED_READ_DIRS}")

def _ensure_dir(path: str):
    """Ensure parent directory exists."""
    parent = os.path.dirname(path)
    if parent and not os.path.exists(parent):
        os.makedirs(parent, exist_ok=True)

# ── action handlers ───────────────────────────────────────────────

def handle_write(action: dict) -> dict:
    path = action.get("path", "")
    content = action.get("content", "")
    abs_path = os.path.abspath(path)
    _check_write_permission(abs_path)
    _ensure_dir(abs_path)
    with open(abs_path, "w") as f:
        f.write(content)
    return {
        "status": "ok",
        "action": "write",
        "path": abs_path,
        "bytes": len(content),
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }

def handle_read(action: dict) -> dict:
    path = action.get("path", "")
    abs_path = os.path.abspath(path)
    _check_read_permission(abs_path)
    if not os.path.exists(abs_path):
        return {
            "status": "error",
            "action": "read",
            "path": abs_path,
            "error": "file_not_found",
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }
    with open(abs_path, "r") as f:
        content = f.read()
    return {
        "status": "ok",
        "action": "read",
        "path": abs_path,
        "content": content,
        "bytes": len(content),
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }

def handle_ensure_dir(action: dict) -> dict:
    path = action.get("path", "")
    abs_path = os.path.abspath(path)
    _check_write_permission(abs_path)
    os.makedirs(abs_path, exist_ok=True)
    return {
        "status": "ok",
        "action": "ensure_dir",
        "path": abs_path,
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }

def handle_list_dir(action: dict) -> dict:
    path = action.get("path", "")
    abs_path = os.path.abspath(path)
    _check_read_permission(abs_path)
    if not os.path.exists(abs_path):
        return {
            "status": "error",
            "action": "list_dir",
            "path": abs_path,
            "error": "dir_not_found",
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }
    entries = os.listdir(abs_path)
    return {
        "status": "ok",
        "action": "list_dir",
        "path": abs_path,
        "entries": entries,
        "count": len(entries),
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }

def handle_append(action: dict) -> dict:
    path = action.get("path", "")
    content = action.get("content", "")
    abs_path = os.path.abspath(path)
    _check_write_permission(abs_path)
    _ensure_dir(abs_path)
    with open(abs_path, "a") as f:
        f.write(content)
    return {
        "status": "ok",
        "action": "append",
        "path": abs_path,
        "bytes": len(content),
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }

# ── router ────────────────────────────────────────────────────────

def route_action(action: dict) -> dict:
    kind = action.get("action", "")
    if kind == "write":
        return handle_write(action)
    elif kind == "read":
        return handle_read(action)
    elif kind == "ensure_dir":
        return handle_ensure_dir(action)
    elif kind == "list_dir":
        return handle_list_dir(action)
    elif kind == "append":
        return handle_append(action)
    else:
        return {
            "status": "error",
            "action": kind,
            "error": f"unknown_action: {kind}",
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }

# ── CLI entry point ───────────────────────────────────────────────

def main():
    if len(sys.argv) < 2:
        print("Usage: python scripts/local_action_runner.py '<json_action>'", file=sys.stderr)
        print("   or: python scripts/local_action_runner.py --stdin  (read from stdin)", file=sys.stderr)
        sys.exit(1)

    if sys.argv[1] == "--stdin":
        raw = sys.stdin.read()
    else:
        raw = sys.argv[1]

    try:
        action = json.loads(raw)
    except json.JSONDecodeError as e:
        result = {
            "status": "error",
            "error": f"json_parse_error: {e}",
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }
        print(json.dumps(result))
        sys.exit(1)

    try:
        result = route_action(action)
    except PermissionError as e:
        result = {
            "status": "error",
            "action": action.get("action", "unknown"),
            "error": f"permission_denied: {e}",
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }
    except Exception as e:
        result = {
            "status": "error",
            "action": action.get("action", "unknown"),
            "error": f"unexpected_error: {e}",
            "traceback": traceback.format_exc(),
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }

    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
</content>
</write_to_file>

## Step 5: Create test script

<write_to_file>
<path>scripts/test_local_action_runner_write.py</path>
<content>#!/usr/bin/env python3
"""
test_local_action_runner_write.py

Tests that local_action_runner.py performs real file writes.
Creates runtime/artifacts/real_file_ops_probe.txt with content REAL_FILE_OPS_OK.
Exits with code 0 on success, 1 on failure.
"""

import os
import sys
import json
import subprocess

PROBE_PATH = "runtime/artifacts/real_file_ops_probe.txt"
RUNNER_SCRIPT = "scripts/local_action_runner.py"

def main():
    print("=== Test: local_action_runner real file write ===")
    print(f"Target: {PROBE_PATH}")

    # Ensure directory exists
    os.makedirs("runtime/artifacts", exist_ok=True)

    # Build write action
    write_action = {
        "action": "write",
        "path": PROBE_PATH,
        "content": "REAL_FILE_OPS_OK"
    }

    # Serialize to JSON
    action_json = json.dumps(write_action)

    # Invoke runner via subprocess
    print(f"Running: python {RUNNER_SCRIPT} '<action>'")
    result = subprocess.run(
        ["python", RUNNER_SCRIPT, action_json],
        capture_output=True,
        text=True,
        cwd="."  # use current directory for relative paths
    )

    # Print output
    print("--- stdout ---")
    print(result.stdout)
    if result.stderr:
        print("--- stderr ---")
        print(result.stderr)

    # Parse result JSON
    try:
        output = json.loads(result.stdout)
    except json.JSONDecodeError:
        print("FAIL: Could not parse runner output as JSON")
        sys.exit(1)

    # Check status
    if output.get("status") != "ok":
        print(f"FAIL: Runner returned status={output.get('status')}, error={output.get('error')}")
        sys.exit(1)

    # Check file exists
    if not os.path.exists(PROBE_PATH):
        print(f"FAIL: File {PROBE_PATH} was not created")
        sys.exit(1)

    # Check content
    with open(PROBE_PATH, "r") as f:
        content = f.read().strip()

    if content != "REAL_FILE_OPS_OK":
        print(f"FAIL: File content mismatch. Got '{content}', expected 'REAL_FILE_OPS_OK'")
        sys.exit(1)

    print(f"PASS: File {PROBE_PATH} exists with correct content.")
    print("LOCAL_FILE_OPS_PASS")
    print("=== Test passed ===")
    sys.exit(0)

if __name__ == "__main__":
    main()
</content>
</write_to_file>

## Step 6: Run the test

<execute_command>
<command>python scripts/test_local_action_runner_write.py</command>
</execute_command>