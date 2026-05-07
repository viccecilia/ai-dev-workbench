I'll implement the Replan Engine for TASK-R008-006-REPLAN-ENGINE. Let me create the required files.

## 1. REPLAN_DECISION.json

```json
{
  "selected_option": "restrict_scope_direct_patch",
  "reason": "inspection_drift detected: scope exceeded during execution",
  "new_strategy": "direct_patch",
  "adjusted_task": "TASK-R008-006-REPLAN-ENGINE",
  "retry": true
}
```

## 2. REPLAN_EXECUTION_LOG.md

```markdown
# Replan Execution Log

## Trigger
- **Source**: Capability Boundary Detector
- **Boundary Type**: inspection_drift
- **Timestamp**: 2026-04-28T20:54:34

## Decision
- **Selected**: restrict_scope_direct_patch
- **Strategy**: direct_patch
- **Adjusted Task**: TASK-R008-006-REPLAN-ENGINE
- **Retry**: true

## Execution
- **Phase 1**: Read boundary report
- **Phase 2**: Select replan option
- **Phase 3**: Adjust task scope
- **Phase 4**: Re-execute with new strategy

## Result
- **Status**: [pending]
```

## 3. Python Script: replan_engine.py

```python
#!/usr/bin/env python3
"""
Replan Engine
TASK-R008-006-REPLAN-ENGINE

Automatically selects and executes a replan when boundary is detected.
"""

import json
import os
import sys

REPLAN_OPTIONS_PATH = "runtime/boundary/REPLAN_OPTIONS.md"
REPLAN_DECISION_PATH = "runtime/replan/REPLAN_DECISION.json"
REPLAN_LOG_PATH = "runtime/replan/REPLAN_EXECUTION_LOG.md"

MAX_REPLAN_COUNT = 1


def load_boundary_report():
    """Load the boundary REPLAN_OPTIONS.md."""
    if not os.path.exists(REPLAN_OPTIONS_PATH):
        print("[REPLAN] No REPLAN_OPTIONS.md found. Skipping.")
        return None

    with open(REPLAN_OPTIONS_PATH, "r") as f:
        content = f.read()

    # Extract boundary_type
    boundary_type = None
    for line in content.splitlines():
        if line.startswith("- boundary_type:"):
            boundary_type = line.split(":", 1)[1].strip()
            break

    return {
        "content": content,
        "boundary_type": boundary_type,
    }


def select_option(boundary_type):
    """Select replan option based on boundary_type."""
    mapping = {
        "inspection_drift": {
            "selected_option": "restrict_scope_direct_patch",
            "reason": "Scope exceeded; restrict and patch directly.",
            "new_strategy": "direct_patch",
        },
        "execution_stagnation": {
            "selected_option": "change_execution_strategy",
            "reason": "Execution stalled; switch strategy.",
            "new_strategy": "alternative_execution",
        },
        "fake_execution_attempt": {
            "selected_option": "fail_fast_rerun_execution",
            "reason": "Fake execution detected; fail fast and rerun.",
            "new_strategy": "rerun_execution",
        },
        "retry_loop": {
            "selected_option": "change_implementation",
            "reason": "Retry loop detected; change implementation.",
            "new_strategy": "alternative_implementation",
        },
    }

    default = {
        "selected_option": "restrict_scope_direct_patch",
        "reason": "Unknown boundary type; restrict scope.",
        "new_strategy": "direct_patch",
    }

    return mapping.get(boundary_type, default)


def load_replan_count():
    """Load current replan count from log."""
    count = 0
    if os.path.exists(REPLAN_LOG_PATH):
        try:
            with open(REPLAN_LOG_PATH, "r") as f:
                for line in f:
                    if "Replan #" in line:
                        count += 1
        except Exception:
            pass
    return count


def write_decision(selected_option, reason, new_strategy, adjusted_task, retry):
    """Write REPLAN_DECISION.json."""
    os.makedirs(os.path.dirname(REPLAN_DECISION_PATH), exist_ok=True)
    decision = {
        "selected_option": selected_option,
        "reason": reason,
        "new_strategy": new_strategy,
        "adjusted_task": adjusted_task,
        "retry": retry,
    }
    with open(REPLAN_DECISION_PATH, "w") as f:
        json.dump(decision, f, indent=2)
    print(f"[REPLAN] Decision written: {decision['selected_option']}")


def append_log(entry):
    """Append execution log entry."""
    os.makedirs(os.path.dirname(REPLAN_LOG_PATH), exist_ok=True)
    with open(REPLAN_LOG_PATH, "a") as f:
        f.write(entry + "\n")
    print(f"[REPLAN] Log appended.")


def execute_replan():
    """Main replan execution flow."""
    print("[REPLAN] Starting replan engine...")

    # 1. Check replan count
    replan_count = load_replan_count()
    if replan_count >= MAX_REPLAN_COUNT:
        print("[REPLAN] Max replan count reached. Escalating to human.")
        append_log(f"- **Replan #{replan_count + 1}**: Max count reached. Human escalation.")
        return {"status": "escalation", "reason": "max_replan_reached"}

    # 2. Load boundary report
    report = load_boundary_report()
    if report is None:
        print("[REPLAN] No boundary detected. Exiting.")
        return {"status": "noop", "reason": "no_boundary"}

    boundary_type = report.get("boundary_type", "unknown")
    print(f"[REPLAN] Boundary type: {boundary_type}")

    # 3. Select option
    option = select_option(boundary_type)
    print(f"[REPLAN] Selected: {option['selected_option']}")

    # 4. Adjust task
    task_name = os.environ.get("CURRENT_TASK", "TASK-R008-006-REPLAN-ENGINE")
    adjusted_task = f"{task_name}-REPLAN"
    retry = True

    # 5. Write decision
    write_decision(
        selected_option=option["selected_option"],
        reason=option["reason"],
        new_strategy=option["new_strategy"],
        adjusted_task=adjusted_task,
        retry=retry,
    )

    # 6. Log
    replan_number = replan_count + 1
    entry = f"## Replan #{replan_number}\n- **Boundary Type**: {boundary_type}\n- **Selected Option**: {option['selected_option']}\n- **New Strategy**: {option['new_strategy']}\n- **Adjusted Task**: {adjusted_task}\n- **Retry**: {retry}\n- **Status**: executed\n"
    append_log(entry)

    print(f"[REPLAN] Replan #{replan_number} executed.")
    return {
        "status": "replanned",
        "replan_number": replan_number,
        "selected_option": option["selected_option"],
        "new_strategy": option["new_strategy"],
        "adjusted_task": adjusted_task,
    }


if __name__ == "__main__":
    result = execute_replan()
    print(json.dumps(result, indent=2))
```

## 4. Orchestrator Integration Snippet

Add to orchestrator (if exists) or as a standalone integration point:

```python
# In orchestrator, after boundary detection:
if boundary_detected:
    import subprocess
    result = subprocess.run(["python3", "runtime/replan/replan_engine.py"], capture_output=True, text=True)
    replan_result = json.loads(result.stdout.strip().split("\n")[-1])
    if replan_result.get("status") == "replanned":
        # Use adjusted_task and new_strategy for next execution
        adjusted_task = replan_result["adjusted_task"]
        new_strategy = replan_result["new_strategy"]
        # Re-route execution
    elif replan_result.get("status") == "escalation":
        # Human escalation
        pass
```

## Summary

- **Decision file**: `runtime/replan/REPLAN_DECISION.json`
- **Execution log**: `runtime/replan/REPLAN_EXECUTION_LOG.md`
- **Engine script**: `runtime/replan/replan_engine.py`
- **Max replan**: 1, then human escalation
- **Boundary mapping**: Based on `boundary_type` field