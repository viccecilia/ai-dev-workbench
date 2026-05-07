
# TASK-R007-005-SELF-IMPROVEMENT-LAYER

Round: TASK-R007

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-04-29T13:59:39

Prompt Summary:
TASK-R007-005-SELF-IMPROVEMENT-LAYER

目标：
建立 Workbench Self-Improvement Layer，让系统能从 retry、observer、execution、validation、commit 记录中自动总结失败趋势、模型表现、prompt 改进建议、技能升级建议和下一轮系统进化方向。

允许修改：
- scripts/
- runtime/self_improvement/
- runtime/retry/
- runtime/observer/
- runtime/feedback/
- runtime/execution_commit/
- runtime/validation/

禁止修改：
- queue core
- validator core
- memory/context brain core
- product业务代码
- UI页面代码
- 数据库 schema
- 自动改写蓝图

必须实现：

1. 新增目录：
runtime/self_improvement/

2. 新增脚本：
scripts/self_improvement_analyzer.py

3. 必须读取：
- runtime/retry/RETRY_HISTORY.json
- runtime/retry/RETRY_RESULT.json
- runtime/observer/FAILURE_PATTERNS.json
- runtime/observer/FILE_CHANGE_HISTORY.json
- runtime/observer/LATEST_DRIFT_REPORT.md
- runtime/feedback/latest_result.json
- runtime/execution_commit/COMMIT_STATUS.json
- runtime/execution_commit/FILE_WRITE_AUDIT.json
- runtime/validation/
- worktrees/task-*/result.json

4. 必须生成：
- runtime/self_improvement/FAILURE_TRENDS.json
- runtime/self_improveme
