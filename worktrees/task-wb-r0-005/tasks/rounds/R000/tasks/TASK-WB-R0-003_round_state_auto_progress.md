### TASK-WB-R0-003 Round 状态自动推进

**Priority:** P0
**Status:** pending
**Agent Type:** backend
**Related Files:** scripts/round_service.py, scripts/task_service.py, scripts/task_queue_service.py, scripts/dashboard_state_service.py
**Tests to Run:** python -m py_compile scripts/round_service.py
python -m py_compile scripts/dashboard_state_service.py
**Done Definition:** Round 状态可根据任务状态自动从 planned/queued/running/awaiting_verification/passed/partial_pass/failed 推进。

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
