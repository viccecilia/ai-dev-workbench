# R002-1 Acceptance Checklist

## 必须通过

- [ ] `python -m scripts.multi_agent_orchestrator_service --task TASK-R002-001-DEMO` 可以运行
- [ ] 生成 `runtime/multi_agent/TASK-R002-001-DEMO/execution_plan.json`
- [ ] 生成 `runtime/multi_agent/TASK-R002-001-DEMO/execution_result.json`
- [ ] 生成 `runtime/multi_agent/TASK-R002-001-DEMO/review_report.json`
- [ ] 生成 `runtime/multi_agent/TASK-R002-001-DEMO/CODEX_MULTI_AGENT_CONTEXT.md`
- [ ] 生成或更新 `memory/agents/agent_registry.json`
- [ ] reviewer recommendation 为 `pass_to_codex` 或 `retry_planning`

## 建议命令

```powershell
python -m scripts.multi_agent_orchestrator_service --task TASK-R002-001-DEMO --task-text "Create a minimal smoke test for skill selector service"
```

## 通过后说明

R002-1 通过后，系统具备：

```text
task
→ planner
→ executor context
→ reviewer
→ codex handoff
```

这代表多代理层骨架已经成立。
