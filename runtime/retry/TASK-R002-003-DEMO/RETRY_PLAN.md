# Self-Healing Retry Plan

## Round

R002-6

## Task

`TASK-R002-003-DEMO`

## Status

`waiting_for_codex_execution`

## Strategy

`execute_codex_first`

## Severity

`normal`

## Description

A standard artifact contract exists, but the real Codex execution result is still pending.

## Retry Reasons

- codex_execution_missing

## Next Action

`run_codex_or_executor`

## Retry Prompt

```text
Retry task `TASK-R002-003-DEMO` using strategy `execute_codex_first`.

Reasons:
- codex_execution_missing

Instructions:
- Do not repeat completed work.
- Use existing CODEX_CONTEXT.md and CODEX_MULTI_AGENT_CONTEXT.md when available.
- If context is insufficient, regenerate context before execution.
- Write final execution artifacts to runtime/results/TASK-R002-003-DEMO/.
- Ensure result.json, patch.diff, logs.txt, and verification.json exist.

```

## Suggested Commands

```powershell
# Run Codex or your executor for TASK-R002-003-DEMO, then update runtime/results/TASK-R002-003-DEMO/result.json
```
```powershell
python -m scripts.codex_result_review_bridge --task TASK-R002-003-DEMO --result-path runtime/results/TASK-R002-003-DEMO/result.json
```
