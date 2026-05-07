I'll create the ROUND_BOOTSTRAP.md system that automatically assembles context before every execution round.

## File: `ROUND_BOOTSTRAP.md`

```markdown
# ROUND BOOTSTRAP CONTEXT

## System Identity
- **Task ID**: {{ ASSIGNED_TASK_ID }}
- **Project**: Workbench
- **Round**: {{ CURRENT_ROUND }}
- **Phase**: {{ CURRENT_PHASE }}

## Architecture Constraints
- **Execution Model**: Controlled (no autonomous tool calls without explicit approval)
- **Memory Type**: File-based (no vector DB, no persistent agent memory)
- **Context Assembly**: Automatic per-round bootstrap
- **Output Format**: Exact file content or patch instructions only

## Active Constraints
1. Do not invent unverified tool names
2. Do not call tools not explicitly defined in system prompt
3. Do not change working files without explicit round instruction
4. Do not output fake execution results
5. Only reference existing capabilities, do not hallucinate missing ones

## Prior Failures (Cumulative)
- [ ] (reset per session if no registry exists)
- [ ] (last round errors logged here)

## Available Capabilities
| Capability | Status | Last Verified |
|---|---|---|
| File read | ✅ Available | (last round) |
| File write | ✅ Available | (last round) |
| Bash execute | ✅ Available | (last round) |
| Code search | ✅ Available | (last round) |
| File patch | ✅ Available | (last round) |
| Task status | ✅ Available | (last round) |
| {PROJECT_SPECIFIC_CAPABILITIES} | ... | ... |

## Current Task Decomposition
1. {TASK_STEP_1}
2. {TASK_STEP_2}
3. {TASK_STEP_3}

## Memory Check
- [ ] Is project identity loaded?
- [ ] Are architecture constraints loaded?
- [ ] Are prior failures loaded?
- [ ] Are available capabilities verified?
- [ ] Is current phase confirmed?

---

**This file is auto-assembled before every round execution. It must be read at the start of every round.**
```

## Implementation: `bootstrap.sh`

This script regenerates `ROUND_BOOTSTRAP.md` before each execution round:

```bash
#!/usr/bin/env bash
# bootstrap.sh - Auto-assemble ROUND_BOOTSTRAP.md before each execution round
# Usage: source ./bootstrap.sh $ROUND_ID $TASK_ID

set -euo pipefail

ROUND_ID="${1:-UNKNOWN}"
TASK_ID="${2:-UNKNOWN}"

BOOTSTRAP_FILE="ROUND_BOOTSTRAP.md"
STATE_DIR=".workbench/state"
FAILURE_LOG="$STATE_DIR/failures.log"
CAPABILITY_REGISTRY="CAPABILITY_REGISTRY.md"
TASK_DECOMPOSITION=".workbench/tasks/$TASK_ID/decomposition.md"

mkdir -p "$STATE_DIR"
mkdir -p ".workbench/tasks/$TASK_ID"

# Load phase from state file
PHASE_FILE="$STATE_DIR/current_phase"
if [ -f "$PHASE_FILE" ]; then
    CURRENT_PHASE=$(cat "$PHASE_FILE")
else
    CURRENT_PHASE="INIT"
    echo "INIT" > "$PHASE_FILE"
fi

# Load prior failures
FAILURES=""
if [ -f "$FAILURE_LOG" ]; then
    FAILURES=$(cat "$FAILURE_LOG" | head -20)
else
    FAILURES="- (none recorded)"
fi

# Load capability registry
CAPABILITIES=""
if [ -f "$CAPABILITY_REGISTRY" ]; then
    CAPABILITIES=$(cat "$CAPABILITY_REGISTRY")
else
    CAPABILITIES=$(cat <<'CAPEOF'
| Capability | Status | Last Verified |
|---|---|---|
| File read | ✅ Available | UNKNOWN |
| File write | ✅ Available | UNKNOWN |
| Bash execute | ✅ Available | UNKNOWN |
| Code search | ✅ Available | UNKNOWN |
| File patch | ✅ Available | UNKNOWN |
| Task status | ✅ Available | UNKNOWN |
CAPEOF
)
fi

# Load task decomposition
DECOMPOSITION="1. (no decomposition loaded)"
if [ -f "$TASK_DECOMPOSITION" ]; then
    DECOMPOSITION=$(cat "$TASK_DECOMPOSITION")
fi

# Generate bootstrap file
cat > "$BOOTSTRAP_FILE" << BOOTSTRAPEOF
# ROUND BOOTSTRAP CONTEXT

## System Identity
- **Task ID**: $TASK_ID
- **Project**: Workbench
- **Round**: $ROUND_ID
- **Phase**: $CURRENT_PHASE

## Architecture Constraints
- **Execution Model**: Controlled (no autonomous tool calls without explicit approval)
- **Memory Type**: File-based (no vector DB, no persistent agent memory)
- **Context Assembly**: Automatic per-round bootstrap
- **Output Format**: Exact file content or patch instructions only

## Active Constraints
1. Do not invent unverified tool names
2. Do not call tools not explicitly defined in system prompt
3. Do not change working files without explicit round instruction
4. Do not output fake execution results
5. Only reference existing capabilities, do not hallucinate missing ones

## Prior Failures (Cumulative)
$FAILURES

## Available Capabilities
$CAPABILITIES

## Current Task Decomposition
$DECOMPOSITION

## Memory Check
- [ ] Is project identity loaded?
- [ ] Are architecture constraints loaded?
- [ ] Are prior failures loaded?
- [ ] Are available capabilities verified?
- [ ] Is current phase confirmed?

---

**This file is auto-assembled before every round execution. It must be read at the start of every round.**
BOOTSTRAPEOF

echo "[BOOTSTRAP] $BOOTSTRAP_FILE generated for Round $ROUND_ID (Phase: $CURRENT_PHASE)"
```

## File: `CAPABILITY_REGISTRY.md` (default)

```markdown
# Capability Registry

| Capability | Status | Last Verified |
|---|---|---|
| File read | ✅ Available | (not verified) |
| File write | ✅ Available | (not verified) |
| Bash execute | ✅ Available | (not verified) |
| Code search | ✅ Available | (not verified) |
| File patch | ✅ Available | (not verified) |
| Task status | ✅ Available | (not verified) |
```

## File: `.workbench/state/current_phase`

```
INIT
```

## File: `.workbench/state/failures.log`

```
- (none recorded)
```

## Integration Hook

Add this to your system prompt or shell init:

```bash
# In .bashrc or execution entry point:
source ./bootstrap.sh $CURRENT_ROUND $CURRENT_TASK
cat ROUND_BOOTSTRAP.md
```

---

All files are now ready. The bootstrap assembles automatically every round, preventing context loss, drift, and hallucinated capabilities.