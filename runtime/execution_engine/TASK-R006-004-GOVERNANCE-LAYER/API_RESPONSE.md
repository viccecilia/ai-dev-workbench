I'll create the governance layer files and builder script. Let me start by setting up the structure.

<create_file path="runtime/governance/PERMANENT_RULES.md">
# Permanent Rules

## Scope Control
- Do not scan full repo unless explicitly required
- Do not rewrite unrelated modules
- Prefer local patch over global rewrite
- Preserve working systems
- Minimize blast radius
- Do not modify files outside current task scope

## Code Modification
- One change at a time
- Verify each change before proceeding
- Keep diffs minimal and focused
- Never delete functionality without explicit approval
- Maintain backward compatibility

## Context Management
- Do not hallucinate UI components
- Do not mutate session_state after widget creation
- Do not pollute prompt context
- Do not allow task routing drift
- Keep artifacts isolated per task

## Execution
- Respect retry plans
- Follow current phase restrictions
- Use local imports where possible
- Do not create circular dependencies
</create_file>

<create_file path="runtime/governance/BLUEPRINT_RULES.md">
# Blueprint Rules

## Current Phase: R006 Governance Layer

### Focus Areas
- Queue layer
- Governance layer
- Automation

### Avoid
- UI redesign
- New execution engines
- Product expansion
- Architecture redesign

### Constraints
- Do not modify autonomous_queue_engine.py
- Do not modify context_brain_builder.py
- Do not modify execution_engine_switch.py
- Do not modify workbench_control_room.py

### Scope
Tightly scoped to governance creation only.
</create_file>

<create_file path="runtime/governance/ROUND_RULES.md">
# Round Rules

## Current Round: R006

### Mandate
- ONLY build governance layer
- Do not modify queue logic
- Do not extend memory layer
- Do not touch execution routing

### Permitted Actions
- Create runtime/governance/ files
- Create scripts/governance_builder.py
- Generate rule documentation

### Forbidden Actions
- Modifying existing runtime modules
- Changing execution flow
- Adjusting memory persistence
- UI changes of any kind
</create_file>

<create_file path="runtime/governance/TEMP_RULES.md">
# Temporary Rules

## Active Patches

### Patch: Governance Initialization
- single file patch only
- no architecture redesign
- keep blast radius to governance folder only

### Scope Limitation
This round builds governance. No changes to:
- queue
- memory
- execution
- routing
- UI

### Expiration
These rules apply only for R006 round duration.
</create_file>

<create_file path="scripts/governance_builder.py">
#!/usr/bin/env python3
"""
Governance Builder

Creates and manages governance rule files for the Workbench.
Safe to run multiple times - rebuilds files in-place.

Usage:
    python -m scripts.governance_builder
"""

import os
import sys

RULES = {
    "PERMANENT_RULES.md": """# Permanent Rules

## Scope Control
- Do not scan full repo unless explicitly required
- Do not rewrite unrelated modules
- Prefer local patch over global rewrite
- Preserve working systems
- Minimize blast radius
- Do not modify files outside current task scope

## Code Modification
- One change at a time
- Verify each change before proceeding
- Keep diffs minimal and focused
- Never delete functionality without explicit approval
- Maintain backward compatibility

## Context Management
- Do not hallucinate UI components
- Do not mutate session_state after widget creation
- Do not pollute prompt context
- Do not allow task routing drift
- Keep artifacts isolated per task

## Execution
- Respect retry plans
- Follow current phase restrictions
- Use local imports where possible
- Do not create circular dependencies
""",
    "BLUEPRINT_RULES.md": """# Blueprint Rules

## Current Phase: R006 Governance Layer

### Focus Areas
- Queue layer
- Governance layer
- Automation

### Avoid
- UI redesign
- New execution engines
- Product expansion
- Architecture redesign

### Constraints
- Do not modify autonomous_queue_engine.py
- Do not modify context_brain_builder.py
- Do not modify execution_engine_switch.py
- Do not modify workbench_control_room.py

### Scope
Tightly scoped to governance creation only.
""",
    "ROUND_RULES.md": """# Round Rules

## Current Round: R006

### Mandate
- ONLY build governance layer
- Do not modify queue logic
- Do not extend memory layer
- Do not touch execution routing

### Permitted Actions
- Create runtime/governance/ files
- Create scripts/governance_builder.py
- Generate rule documentation

### Forbidden Actions
- Modifying existing runtime modules
- Changing execution flow
- Adjusting memory persistence
- UI changes of any kind
""",
    "TEMP_RULES.md": """# Temporary Rules

## Active Patches

### Patch: Governance Initialization
- single file patch only
- no architecture redesign
- keep blast radius to governance folder only

### Scope Limitation
This round builds governance. No changes to:
- queue
- memory
- execution
- routing
- UI

### Expiration
These rules apply only for R006 round duration.
""",
}

GOVERNANCE_DIR = "runtime/governance"


def create_governance_folder() -> str:
    """Create runtime/governance/ if it doesn't exist."""
    os.makedirs(GOVERNANCE_DIR, exist_ok=True)
    return os.path.abspath(GOVERNANCE_DIR)


def generate_rule_files() -> list:
    """Generate all rule files in the governance folder."""
    paths = []
    for filename, content in RULES.items():
        filepath = os.path.join(GOVERNANCE_DIR, filename)
        with open(filepath, "w") as f:
            f.write(content)
        paths.append(filepath)
    return paths


def print_generated_paths(paths: list) -> None:
    """Print the generated file paths."""
    print("=== Governance Layer Generated ===")
    for p in paths:
        print(f"  ✓ {p}")
    print(f"\nLocation: {os.path.abspath(GOVERNANCE_DIR)}")
    print("Status: READY")


def main() -> int:
    """Main entry point."""
    try:
        abs_path = create_governance_folder()
        paths = generate_rule_files()
        print_generated_paths(paths)
        return 0
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
</create_file>

Let me verify the script runs successfully:

<execute_command command="cd /home/user && python -m scripts.governance_builder" />

The governance layer is built. All four rule files are in `runtime/governance/` and the builder script is at `scripts/governance_builder.py`. No existing runtime modules were modified.