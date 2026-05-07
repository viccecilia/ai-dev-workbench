#!/usr/bin/env python3
"""
R006-004B: Runtime Retry Executor
Upgrades Autonomous Retry Layer from static policy to runtime executor.

Reads:
- runtime/observer/LATEST_DRIFT_REPORT.md
- runtime/execution_commit/COMMIT_STATUS.json
- runtime/feedback/latest_result.json
- runtime/validation/

Decides: retry / rollback / block / escalate
If retry: re-invoke current task executor, then re-run validator, commit check, observer.
Max retries enforced.
On failure: blocked state with HUMAN_ESCALATION.md
"""

import os
import json
import sys
import time
import datetime
import subprocess
import traceback
from pathlib import Path

# ─── Paths ────────────────────────────────────────────────────────
RUNTIME_DIR = Path("runtime")
RETRY_DIR = RUNTIME_DIR / "retry"
OBSERVER_DIR = RUNTIME_DIR / "observer"
EXEC_COMMIT_DIR = RUNTIME_DIR / "execution_commit"
FEEDBACK_DIR = RUNTIME_DIR / "feedback"
VALIDATION_DIR = RUNTIME_DIR / "validation"

RETRY_EXECUTION_LOG = RETRY_DIR / "RETRY_EXECUTION_LOG.json"
RETRY_RESULT = RETRY_DIR / "RETRY_RESULT.json"
RETRY_HISTORY = RETRY_DIR / "RETRY_HISTORY.json"
HUMAN_ESCALATION = RETRY_DIR / "HUMAN_ESCALATION.md"

MAX_RETRIES = 3

# ─── Helpers ──────────────────────────────────────────────────────

def ensure_dir(path: Path):
    path.mkdir(parents=True, exist_ok=True)

def read_json(path: Path):
    if not path.exists():
        return None
    try:
        with open(path, "r") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return None

def write_json(path: Path, data):
    ensure_dir(path.parent)
    with open(path, "w") as f:
        json.dump(data, f, indent=2)

def read_file(path: Path):
    if not path.exists():
        return ""
    try:
        with open(path, "r") as f:
            return f.read()
    except IOError:
        return ""

def write_file(path: Path, content: str):
    ensure_dir(path.parent)
    with open(path, "w") as f:
        f.write(content)

def timestamp():
    return datetime.datetime.utcnow().isoformat() + "Z"

def load_history():
    data = read_json(RETRY_HISTORY)
    if data is None or not isinstance(data, list):
        return []
    return data

def save_history(history: list):
    write_json(RETRY_HISTORY, history)

# ─── Data Collection ─────────────────────────────────────────────

def collect_inputs():
    """Gather all retry-relevant runtime signals."""
    state = {
        "timestamp": timestamp(),
        "observer_drift": None,
        "commit_status": None,
        "latest_result": None,
        "validation_reports": [],
    }

    # 1. LATEST_DRIFT_REPORT.md
    drift_path = OBSERVER_DIR / "LATEST_DRIFT_REPORT.md"
    drift_content = read_file(drift_path)
    if drift_content:
        state["observer_drift"] = drift_content
        # Simple heuristic: if drift report contains "ERROR" or "FAIL" or "drift detected"
        lower = drift_content.lower()
        state["drift_has_error"] = any(kw in lower for kw in ["error", "fail", "drift detected", "critical", "blocked"])
        state["drift_has_warning"] = "warning" in lower
    else:
        state["drift_has_error"] = False
        state["drift_has_warning"] = False

    # 2. COMMIT_STATUS.json
    commit_data = read_json(EXEC_COMMIT_DIR / "COMMIT_STATUS.json")
    state["commit_status"] = commit_data or {}
    if commit_data:
        state["commit_failed"] = commit_data.get("status") in ("failed", "error", "blocked")
        state["commit_passed"] = commit_data.get("status") == "passed"
    else:
        state["commit_failed"] = False
        state["commit_passed"] = False

    # 3. latest_result.json
    result_data = read_json(FEEDBACK_DIR / "latest_result.json")
    state["latest_result"] = result_data or {}
    if result_data:
        state["result_status"] = result_data.get("status", "unknown")
        state["result_failed"] = result_data.get("status") in ("failed", "error", "blocked")
        state["result_passed"] = result_data.get("status") == "passed"
    else:
        state["result_status"] = "unknown"
        state["result_failed"] = False
        state["result_passed"] = False

    # 4. Validation reports
    if VALIDATION_DIR.exists():
        for f in sorted(VALIDATION_DIR.iterdir()):
            if f.suffix in (".json", ".md"):
                content = read_file(f)
                state["validation_reports"].append({
                    "file": f.name,
                    "content": content,
                })
    
    return state

# ─── Decision Engine ─────────────────────────────────────────────

def decide_action(state: dict, retry_count: int):
    """
    Deterministic decision logic:
    - If retry_count >= MAX_RETRIES → ESCALATE
    - If commit failed OR result failed OR drift has error → RETRY (if within limit)
    - If drift warning → WARN (still retry if result bad)
    - If all passed → NO_ACTION (success)
    - Otherwise → ESCALATE
    """
    decisions = {
        "action": "UNKNOWN",
        "reason": [],
        "severity": "info",
        "retry_count": retry_count,
    }

    # Exceeded max retries
    if retry_count >= MAX_RETRIES:
        decisions["action"] = "ESCALATE"
        decisions["reason"].append(f"Max retries ({MAX_RETRIES}) reached.")
        decisions["severity"] = "critical"
        return decisions

    # Check failure signals
    failure_signals = []

    if state.get("commit_failed"):
        failure_signals.append("commit_status=failed")
    if state.get("result_failed"):
        failure_signals.append("result_status=failed")
    if state.get("drift_has_error"):
        failure_signals.append("drift_error_detected")

    if failure_signals:
        decisions["action"] = "RETRY"
        decisions["reason"] = failure_signals
        decisions["severity"] = "warning"
        return decisions

    # Warning-only drift: still retry if result status is bad
    if state.get("drift_has_warning") and state.get("result_status") in ("warning", "unknown", "pending"):
        decisions["action"] = "RETRY"
        decisions["reason"] = ["drift_warning + non-passing result"]
        decisions["severity"] = "warning"
        return decisions

    # Result pending/unknown
    if state.get("result_status") in ("unknown", "pending"):
        decisions["action"] = "RETRY"
        decisions["reason"] = ["result_status=unknown/pending"]
        decisions["severity"] = "info"
        return decisions

    # All passed → success
    if state.get("commit_passed") and state.get("result_passed"):
        decisions["action"] = "NO_ACTION"
        decisions["reason"] = ["all_signals_passed"]
        decisions["severity"] = "info"
        decisions["message"] = "Execution chain is healthy. No retry needed."
        return decisions

    # Fallback: escalate
    decisions["action"] = "ESCALATE"
    decisions["reason"].append("ambiguous_state")
    decisions["severity"] = "warning"
    return decisions

# ─── Retry Execution ─────────────────────────────────────────────

def get_current_task():
    """Extract current task identifier from observer or execution_commit."""
    # Try execution_commit first
    commit = read_json(EXEC_COMMIT_DIR / "COMMIT_STATUS.json")
    if commit and commit.get("task_id"):
        return commit["task_id"]
    # Fallback: look for current_task in feedback
    fb = read_json(FEEDBACK_DIR / "latest_result.json")
    if fb and fb.get("task_id"):
        return fb["task_id"]
    return "unknown_task"

def get_executor_command(task_id: str):
    """
    Determine how to re-invoke the current task executor.
    Inspired by scripts/ patterns.
    """
    # Try to find the executor script
    possible_scripts = [
        Path("scripts") / f"execute_{task_id}.sh",
        Path("scripts") / f"run_{task_id}.sh",
        Path("scripts") / "execute_task.sh",
        Path("scripts") / "run_pipeline.sh",
    ]
    for script in possible_scripts:
        if script.exists():
            return ["bash", str(script)]

    # If no script found, try python runner pattern
    runner = Path("scripts") / "task_runner.py"
    if runner.exists():
        return ["python3", str(runner), task_id]

    # Last resort: notify human
    return None

def execute_retry(task_id: str, retry_count: int):
    """Actually perform the retry."""
    log_entry = {
        "timestamp": timestamp(),
        "task_id": task_id,
        "retry_attempt": retry_count + 1,
        "max_retries": MAX_RETRIES,
        "status": "running",
        "command": None,
        "stdout": "",
        "stderr": "",
        "return_code": None,
    }

    cmd = get_executor_command(task_id)
    if cmd is None:
        log_entry["status"] = "failed"
        log_entry["error"] = "No executor command found."
        log_entry["finish_time"] = timestamp()
        return log_entry

    log_entry["command"] = " ".join(cmd)

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300,  # 5 min timeout
        )
        log_entry["return_code"] = result.returncode
        log_entry["stdout"] = result.stdout[-2000:] if len(result.stdout) > 2000 else result.stdout
        log_entry["stderr"] = result.stderr[-2000:] if len(result.stderr) > 2000 else result.stderr

        if result.returncode == 0:
            log_entry["status"] = "success"
        else:
            log_entry["status"] = "failed"
            log_entry["error"] = f"Non-zero exit code {result.returncode}"

    except subprocess.TimeoutExpired:
        log_entry["status"] = "failed"
        log_entry["error"] = "Executor timed out after 300s"
    except Exception as e:
        log_entry["status"] = "failed"
        log_entry["error"] = str(e)

    log_entry["finish_time"] = timestamp()
    return log_entry

# ─── Post-Retry Validation ───────────────────────────────────────

def run_post_retry_validation():
    """
    After a retry, re-run validator, commit check, and observer.
    """
    results = {}
    
    # Run validator if exists
    validator_script = Path("scripts") / "validator.py"
    if validator_script.exists():
        try:
            r = subprocess.run(
                ["python3", str(validator_script)],
                capture_output=True, text=True, timeout=120
            )
            results["validator"] = {
                "exit_code": r.returncode,
                "stdout": r.stdout[-1000:],
                "stderr": r.stderr[-1000:],
            }
        except Exception as e:
            results["validator"] = {"error": str(e)}
    
    # Run commit check if exists
    commit_script = Path("scripts") / "commit_check.sh"
    if commit_script.exists():
        try:
            r = subprocess.run(
                ["bash", str(commit_script)],
                capture_output=True, text=True, timeout=60
            )
            results["commit_check"] = {
                "exit_code": r.returncode,
                "stdout": r.stdout[-1000:],
                "stderr": r.stderr[-1000:],
            }
        except Exception as e:
            results["commit_check"] = {"error": str(e)}
    
    # Run observer if exists
    observer_script = Path("scripts") / "observer.py"
    if observer_script.exists():
        try:
            r = subprocess.run(
                ["python3", str(observer_script)],
                capture_output=True, text=True, timeout=120
            )
            results["observer"] = {
                "exit_code": r.returncode,
                "stdout": r.stdout[-1000:],
                "stderr": r.stderr[-1000:],
            }
        except Exception as e:
            results["observer"] = {"error": str(e)}
    
    return results

# ─── Main Entry Point ────────────────────────────────────────────

def main():
    ensure_dir(RETRY_DIR)
    history = load_history()
    retry_count = len(history)

    print(f"=== Retry Executor ===")
    print(f"Previous retry attempts: {retry_count}")
    print(f"Max retries: {MAX_RETRIES}")

    # Step 1: Collect inputs
    print("\n[1/4] Collecting runtime signals...")
    state = collect_inputs()
    print(f"  Observer drift error: {state.get('drift_has_error')}")
    print(f"  Commit failed: {state.get('commit_failed')}")
    print(f"  Result failed: {state.get('result_failed')}")
    print(f"  Result status: {state.get('result_status')}")

    # Step 2: Decide action
    print("\n[2/4] Deciding action...")
    decision = decide_action(state, retry_count)
    print(f"  Action: {decision['action']}")
    print(f"  Reason: {decision['reason']}")
    print(f"  Severity: {decision['severity']}")

    # Step 3: Execute if RETRY
    execution_log = {
        "timestamp": timestamp(),
        "state_snapshot": state,
        "decision": decision,
        "retry_attempts": [],
    }

    if decision["action"] == "RETRY":
        task_id = get_current_task()
        print(f"\n[3/4] Executing retry #{retry_count + 1} for task: {task_id}")
        
        retry_result = execute_retry(task_id, retry_count)
        execution_log["retry_attempts"].append(retry_result)
        
        # Update history
        history.append(retry_result)
        save_history(history)

        if retry_result["status"] == "success":
            print("  Retry SUCCESS. Running post-retry validation...")
            validation_results = run_post_retry_validation()
            execution_log["post_retry_validation"] = validation_results
            print(f"  Validation results: { {k: v.get('exit_code', 'error') for k, v in validation_results.items()} }")
        else:
            print(f"  Retry FAILED: {retry_result.get('error', 'unknown error')}")

    # Step 4: Escalate if needed
    if decision["action"] == "ESCALATE":
        print("\n[3/4] Escalating to human...")
        escalation_content = f"""# HUMAN ESCALATION

**Timestamp:** {timestamp()}
**Severity:** {decision.get('severity', 'warning')}

## Reason
{chr(10).join(f'- {r}' for r in decision.get('reason', ['Unknown']))}

## Retry Count
{retry_count} / {MAX_RETRIES}

## State Snapshot
- Drift Error: {state.get('drift_has_error')}
- Commit Failed: {state.get('commit_failed')}
- Result Failed: {state.get('result_failed')}
- Result Status: {state.get('result_status')}

## Decision
{json.dumps(decision, indent=2)}

## History
{json.dumps(history, indent=2)}

## Required Human Action
1. Review the runtime logs above.
2. Diagnose root cause.
3. Fix the issue or reset retry counter.
4. Delete this file when resolved.
"""
        write_file(HUMAN_ESCALATION, escalation_content)
        print(f"  Escalation written to {HUMAN_ESCALATION}")
        execution_log["escalation_written"] = True

    elif decision["action"] == "NO_ACTION":
        print("\n[3/4] No action needed. Execution chain healthy.")
        execution_log["no_action"] = True

    # Write final result
    execution_log["finish_time"] = timestamp()
    write_json(RETRY_EXECUTION_LOG, execution_log)
    
    # Write result summary
    result_summary = {
        "timestamp": timestamp(),
        "action": decision["action"],
        "reason": decision["reason"],
        "severity": decision["severity"],
        "retry_count": retry_count,
        "state": {
            "drift_has_error": state.get("drift_has_error"),
            "commit_failed": state.get("commit_failed"),
            "result_failed": state.get("result_failed"),
            "result_status": state.get("result_status"),
        },
        "retry_results": execution_log.get("retry_attempts", []),
    }
    write_json(RETRY_RESULT, result_summary)

    # Also write a summary to stdout
    print("\n=== Summary ===")
    print(f"Action: {decision['action']}")
    print(f"Retry attempts: {len(history)}")
    print(f"Result file: {RETRY_RESULT}")
    if decision['action'] == 'ESCALATE':
        print(f"Escalation file: {HUMAN_ESCALATION}")

    return 0 if decision['action'] in ('NO_ACTION', 'RETRY') else 1

if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        print(f"FATAL: {e}")
        traceback.print_exc()
        sys.exit(2)