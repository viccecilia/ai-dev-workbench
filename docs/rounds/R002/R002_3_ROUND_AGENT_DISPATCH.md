# R002-3 Round Agent Dispatch Service

## Goal

Connect the R002 multi-agent layer into a single dispatch command:

```text
task
→ Planner Agent
→ Executor Agent
→ Reviewer Agent
→ CODEX_MULTI_AGENT_CONTEXT.md
→ inject into CODEX_CONTEXT.md
→ Codex handoff ready
```

## New file

```text
scripts/round_agent_dispatch_service.py
```

## Depends on previous R002 files

```text
scripts/multi_agent_orchestrator_service.py
scripts/multi_agent_context_injector_service.py
```

## Run command

```powershell
python -m scripts.round_agent_dispatch_service --task TASK-R002-002-DEMO --task-text "Create a minimal smoke test for skill selector service"
```

## Expected output

```text
runtime/round_agent_dispatch/TASK-R002-002-DEMO/
├── round_agent_dispatch_report.json
└── ROUND_AGENT_DISPATCH_REPORT.md
```

It also updates:

```text
runtime/codex/CODEX_CONTEXT.md
```

## Meaning

This does not execute Codex directly.

It prepares a safer, structured handoff package that combines:

- selected skills from R001
- planner output from R002
- reviewer recommendation from R002
- final Codex context injection

## Pass criteria

The command should print:

```text
[STATUS] ready_for_codex
[RECOMMENDATION] pass_to_codex
```

If status is not ready, inspect:

```text
runtime/round_agent_dispatch/<TASK_ID>/ROUND_AGENT_DISPATCH_REPORT.md
```
