
# TASK-R007-004-AUTONOMOUS-RETRY-LAYER

Round: TASK-R007-002B-EXECUTION-COMMIT-RELIABILITY

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-04-29T13:50:28

Prompt Summary:
TASK-R007-004-AUTONOMOUS-RETRY-LAYER

目标：

当系统发现：

not_applied
no files modified
commit failed
repeated drift
repeated validation failure

自动决定：

retry current task
rollback previous patch
block execution
escalate to human

输出：

runtime/retry/
├── RETRY_DECISION.json
├── FAILURE_CLASSIFICATION.json
├── RETRY_PLAN.md
└── HUMAN_ESCALATION.md
