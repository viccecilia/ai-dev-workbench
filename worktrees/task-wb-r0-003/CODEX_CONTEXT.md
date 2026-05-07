# CODEX CONTEXT

Generated At: 2026-04-26 17:47:57

## Current Task
- task_code: TASK-WB-R0-003
- title: Round 状态自动推进
- description: python -m py_compile scripts/dashboard_state_service.py

## 任务目的
Round 现在能创建，但还不真正“会动”。

## 具体要求
1. 在 `round_service.py` 增加 `refresh_round_status(round_code)`。
2. 基于该 round 下任务状态自动判断：
   - 全 pending -> queued/planned
   - 存在 running/codex_done/verifying -> running 或 awaiting_verification
   - 全 passed -> passed
   - 有 failed blocker -> failed
   - passed + partial 混合 -> partial_pass
3. `dashboard_state_service.py` 构建快照前自动刷新活跃 round。
4. 保证状态切换有日志记录。

## 验收点
- 不用手工点状态也能自动推进。
- Dashboard 能看到真实 round 状态。
- round_code: R000

## Relevant Lessons
- LESSON-0001 | Python service 必须使用 module 模式运行 | 统一使用 python -m scripts.xxx 的方式运行 Workbench service。

## Blueprint Summary
```json
{
  "message": "task_registry.json not found"
}
```

## Execution Rules
- Avoid duplicate imports
- Run verification after code changes
- Write result.json after task completion
- Use python -m scripts.xxx for services
