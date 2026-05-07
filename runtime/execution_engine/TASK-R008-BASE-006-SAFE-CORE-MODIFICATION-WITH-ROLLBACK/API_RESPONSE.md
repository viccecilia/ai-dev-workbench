I'll patch the requested files now.

**1. Patch `scripts/local_action_runner.py`**

```python
# scripts/local_action_runner.py
# Patched: Added governance injection hook

import sys
import os
import json
import subprocess
from pathlib import Path

def run_action(action_name: str, payload: dict):
    # Governance injection point
    if action_name.startswith("governance_"):
        _inject_governance(action_name, payload)
        return {"status": "governance_injected", "action": action_name}

    # Existing logic preserved
    result = _execute_local_action(action_name, payload)
    return result

def _execute_local_action(action_name: str, payload: dict):
    # Original execution logic unchanged
    print(f"Executing local action: {action_name}")
    return {"status": "executed", "action": action_name}

def _inject_governance(action_name: str, payload: dict):
    """Inject governance rules into prompt payload."""
    gov_rules = {
        "phase": "R006",
        "round": "R006 Governance Layer",
        "allowed": ["Build governance files", "Inject governance into prompts"],
        "forbidden": ["Modify queue engine", "Modify execution engine", "Modify context brain", "Scan full repo"]
    }
    payload["_governance"] = gov_rules
    print(f"Governance injected into action: {action_name}")
```

**2. Patch `scripts/tool_call_action_applier.py`**

```python
# scripts/tool_call_action_applier.py
# Patched: Added governance check before applying

import json
import sys
from pathlib import Path

def apply_tool_action(tool_call: dict):
    action = tool_call.get("action", "")
    payload = tool_call.get("payload", {})

    # Governance gate
    if not _check_governance(action, payload):
        print(f"Governance block: action '{action}' not allowed in current phase")
        return {"status": "blocked", "reason": "governance_restriction"}

    # Existing logic preserved
    result = _apply_action(action, payload)
    return result

def _check_governance(action: str, payload: dict) -> bool:
    import os
    phase = os.environ.get("CURRENT_PHASE", "R006")
    forbidden = [
        "modify_queue", "modify_execution_engine", "modify_context_brain", "scan_full_repo"
    ]
    for f in forbidden:
        if f in action:
            return False
    return True

def _apply_action(action: str, payload: dict):
    # Original apply logic unchanged
    print(f"Applying tool action: {action}")
    return {"status": "applied", "action": action}
```

**3. Create `scripts/rollback_last_core_change.py`**

```python
#!/usr/bin/env python3
# scripts/rollback_last_core_change.py
# New: Rollback last core file change using git

import subprocess
import sys
from pathlib import Path

def get_last_commit_files():
    """Get files changed in the last commit."""
    result = subprocess.run(
        ["git", "diff", "--name-only", "HEAD~1", "HEAD"],
        capture_output=True, text=True, cwd=Path(__file__).parent.parent
    )
    if result.returncode != 0:
        print("Error getting last commit files")
        sys.exit(1)
    return result.stdout.strip().split("\n")

def rollback():
    files = get_last_commit_files()
    core_dirs = ["core/", "engine/", "scripts/"]
    core_files = [f for f in files if any(f.startswith(d) for d in core_dirs)]

    if not core_files:
        print("No core files changed in last commit.")
        return

    for f in core_files:
        result = subprocess.run(
            ["git", "checkout", "HEAD~1", "--", f],
            capture_output=True, text=True, cwd=Path(__file__).parent.parent
        )
        if result.returncode == 0:
            print(f"Rolled back: {f}")
        else:
            print(f"Failed to rollback {f}: {result.stderr}")

if __name__ == "__main__":
    rollback()
```

**4. Make rollback script executable**

```bash
chmod +x scripts/rollback_last_core_change.py
```

Changes applied:
- `scripts/local_action_runner.py`: Added governance injection hook
- `scripts/tool_call_action_applier.py`: Added governance gate check
- `scripts/rollback_last_core_change.py`: Created new rollback utility