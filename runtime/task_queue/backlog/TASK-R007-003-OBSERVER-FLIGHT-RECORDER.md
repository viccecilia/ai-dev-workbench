
# TASK-R007-003-OBSERVER-FLIGHT-RECORDER

Round: TASK-R007-002B-EXECUTION-COMMIT-RELIABILITY

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-04-29T13:47:13

Prompt Summary:
TASK-R007-003-OBSERVER-FLIGHT-RECORDER

目标：
建立 Workbench Observer / Flight Recorder Layer，用来记录 Workbench 每次任务执行轨迹、文件变化、失败模式、跑偏风险和回档信息。

允许修改：
- scripts/
- runtime/observer/
- Workbench 执行结果扫描相关文件
- 可读取 runtime/feedback/
- 可读取 runtime/execution_commit/
- 可读取 runtime/validation/
- 可读取 worktrees/task-*/

禁止修改：
- queue engine 核心逻辑
- validator 核心规则
- memory/context brain 核心逻辑
- 产品业务代码
- UI 页面代码
- 数据库 schema

必须实现：

1. 新增目录：
runtime/observer/

2. 新增脚本：
scripts/observer_flight_recorder.py

3. 每次运行后生成：
- runtime/observer/ACTION_TIMELINE.md
- runtime/observer/LATEST_DRIFT_REPORT.md
- runtime/observer/FILE_CHANGE_HISTORY.json
- runtime/observer/FAILURE_PATTERNS.json
- runtime/observer/ROLLBACK_MANIFEST.json

4. 必须读取并汇总：
- runtime/feedback/latest_result.json
- runtime/execution_commit/COMMIT_STATUS.json
- runtime/execution_commit/FILE_WRITE_AUDIT.json
- runtime/validation/PRE_EXECUTION_VALIDATION.md
- worktrees/task-*/result.json

5. Drift Detection 必须识别：
- not_applied
- no files modified
- compl
