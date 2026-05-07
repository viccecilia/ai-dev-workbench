
# TASK-R007-004B-RETRY-RUNTIME-EXECUTOR

Round: TASK-R007

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-04-29T13:53:36

Prompt Summary:
TASK-R007-004B-RETRY-RUNTIME-EXECUTOR

目标：
让 Autonomous Retry Layer 从静态策略文档升级为真正 runtime retry executor。

允许修改：
- scripts/
- runtime/retry/
- execution scanner hooks

禁止修改：
- queue core
- validator core
- memory core
- product code
- UI

必须实现：

1. 真实读取：
- runtime/observer/LATEST_DRIFT_REPORT.md
- runtime/execution_commit/COMMIT_STATUS.json
- runtime/feedback/latest_result.json
- runtime/validation/

2. 自动判断：
retry / rollback / block / escalate

3. 如果 retry：
自动重新调用当前 task executor

4. retry 后必须重新执行：
- validator
- commit check
- observer

5. 最大 retry 次数限制

6. 如果 retry 失败：
进入 blocked 状态

输出：
runtime/retry/
├── RETRY_EXECUTION_LOG.json
├── RETRY_RESULT.json
├── RETRY_HISTORY.json
├── HUMAN_ESCALATION.md
