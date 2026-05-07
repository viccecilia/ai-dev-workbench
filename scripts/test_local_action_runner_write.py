#!/usr/bin/env python3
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