#!/usr/bin/env python3
"""
Test harness for the Retry Executor decision engine.
Does NOT execute any subprocesses.
"""
import sys
import json
from pathlib import Path

# Import the decision function directly from RETRY_EXECUTOR
# We import by path manipulation
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import importlib.util
spec = importlib.util.spec_from_file_location(
    "retry_executor",
    Path(__file__).parent / "RETRY_EXECUTOR.py"
)
re = importlib.util.module_from_spec(spec)
spec.loader.exec_module(re)

MAX_RETRIES = re.MAX_RETRIES
decide_action = re.decide_action
write_json = re.write_json
RETRY_RESULT = re.RETRY_RESULT

def run_test(name, state, expected_action, retry_count=0):
    decision = decide_action(state, retry_count)
    passed = decision["action"] == expected_action
    print(f"{'✓' if passed else '✗'} {name}")
    print(f"  Expected: {expected_action}, Got: {decision['action']}")
    print(f"  Reason: {decision['reason']}")
    if not passed:
        print(f"  FAIL!")
        return False
    return True

def main():
    print("=== Retry Executor Decision Engine Tests ===\n")
    all_passed = True

    # Test 1: All passed → NO_ACTION
    state = {
        "commit_passed": True,
        "commit_failed": False,
        "result_passed": True,
        "result_failed": False,
        "drift_has_error": False,
        "drift_has_warning": False,
        "result_status": "passed",
    }
    all_passed &= run_test("All signals passed → NO_ACTION", state, "NO_ACTION")

    # Test 2: Commit failed → RETRY
    state = {
        "commit_passed": False,
        "commit_failed": True,
        "result_passed": False,
        "result_failed": False,
        "drift_has_error": False,
        "drift_has_warning": False,
        "result_status": "unknown",
    }
    all_passed &= run_test("Commit failed → RETRY", state, "RETRY")

    # Test 3: Result failed → RETRY
    state = {
        "commit_passed": True,
        "commit_failed": False,
        "result_passed": False,
        "result_failed": True,
        "drift_has_error": False,
        "drift_has_warning": False,
        "result_status": "failed",
    }
    all_passed &= run_test("Result failed → RETRY", state, "RETRY")

    # Test 4: Drift error → RETRY
    state = {
        "commit_passed": True,
        "commit_failed": False,
        "result_passed": True,
        "result_failed": False,
        "drift_has_error": True,
        "drift_has_warning": False,
        "result_status": "passed",
    }
    all_passed &= run_test("Drift error → RETRY", state, "RETRY")

    # Test 5: Exceeded max retries → ESCALATE
    state = {
        "commit_passed": False,
        "commit_failed": True,
        "result_passed": False,
        "result_failed": True,
        "drift_has_error": True,
        "drift_has_warning": False,
        "result_status": "failed",
    }
    all_passed &= run_test("Max retries exceeded → ESCALATE", state, "ESCALATE", retry_count=MAX_RETRIES)

    # Test 6: Drift warning + pending result → RETRY
    state = {
        "commit_passed": True,
        "commit_failed": False,
        "result_passed": False,
        "result_failed": False,
        "drift_has_error": False,
        "drift_has_warning": True,
        "result_status": "pending",
    }
    all_passed &= run_test("Drift warning + pending → RETRY", state, "RETRY")

    # Test 7: Unknown result → RETRY
    state = {
        "commit_passed": True,
        "commit_failed": False,
        "result_passed": False,
        "result_failed": False,
        "drift_has_error": False,
        "drift_has_warning": False,
        "result_status": "unknown",
    }
    all_passed &= run_test("Unknown result → RETRY", state, "RETRY")

    # Test 8: Ambiguous state → ESCALATE
    state = {
        "commit_passed": False,
        "commit_failed": False,
        "result_passed": False,
        "result_failed": False,
        "drift_has_error": False,
        "drift_has_warning": False,
        "result_status": "unknown",
        "missing_signal": True,
    }
    # This one will fall through to escalate because no explicit failure but no pass either
    # Actually: result_status=unknown triggers RETRY, so let's force ambiguous
    state["result_status"] = "ambiguous"
    all_passed &= run_test("Ambiguous state → ESCALATE", state, "ESCALATE")

    print(f"\n{'='*40}")
    if all_passed:
        print("All tests PASSED ✓")
        return 0
    else:
        print("Some tests FAILED ✗")
        return 1

if __name__ == "__main__":
    sys.exit(main())