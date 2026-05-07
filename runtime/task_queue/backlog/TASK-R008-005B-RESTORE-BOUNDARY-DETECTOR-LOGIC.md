
# TASK-R008-005B-RESTORE-BOUNDARY-DETECTOR-LOGIC

Round: TASK-R008

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-04-30T10:44:36

Prompt Summary:
TASK-R008-005B-RESTORE-BOUNDARY-DETECTOR-LOGIC

目标：
恢复 CapabilityBoundaryDetector 原有检测逻辑，只保留 ROUND_RESULT.json 路径修复。

必须保留：
- inspection_drift 检测
- execution_stagnation 检测
- fake_execution_attempt 检测
- retry_loop 检测
- BOUNDARY_REPORT.md
- BOUNDARY_STATE.json
- REPLAN_OPTIONS.md
- ROLLBACK_RECOMMENDATION.md

必须修复：
- ROUND_RESULT.json 写入路径为 runtime/round/ROUND_RESULT.json
- 写入时 merge 保留旧字段

禁止：
- 简化为只检查 task/round id
- 删除 CapabilityBoundaryDetector
- 重写 orchestrator
- 修改 kernel

验收：
触发 fake_execution_attempt 后，runtime/round/ROUND_RESULT.json 包含：
- round_status = blocked
- boundary_detected = true
- boundary_reason
- next_action = replan_required
