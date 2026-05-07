# GOVERNANCE RULES

# PERMANENT_RULES

- Do not scan full repo unless explicitly required.
- Do not rewrite unrelated modules.
- Prefer local patch over architecture rewrite.
- Preserve working systems.
- Minimize blast radius.
- Do not modify database unless explicitly required.
- Do not modify UI unless explicitly required.


# BLUEPRINT_RULES

Current Phase: R006

Focus:
- Queue
- Governance
- Automation

Avoid:
- UI redesign
- New execution engines
- Product expansion
- Architecture rewrite


# ROUND_RULES

Current Round: R006 Governance Layer

Allowed:
- Build governance files
- Inject governance into prompts

Forbidden:
- Modify queue engine
- Modify execution engine
- Modify context brain
- Scan full repo


# TEMP_RULES

Active Patch:
R006-005 Governance Injection

Rules:
- Only patch prompt injection.
- Do not create new architecture.
- Do not touch unrelated files.

----------------------------

# SYSTEM CONTEXT


# ROUND_BOOTSTRAP

Generated At:
2026-04-28T20:54:34.822471

---

## Current Phase
R005 Context Brain

---

## Current Blueprint
See CURRENT_BLUEPRINT.md

---

## Known Capabilities
- Execution engine routing
- Result artifact ingestion
- Code review pipeline
- Visual review pipeline
- Prompt generation
- Task isolation
- Artifact isolation

## Recent Failures
- Retry Exists: retry_plan.json
- Retry Exists: RETRY_PLAN.md
- Do not modify Streamlit session_state after widget creation
- Do not allow task routing drift
- Do not create hallucinated UI rewrites
- Do not pollute prompt context

## Last Round Summary
No previous round summary found.

---

## Recommended Next Task
TASK-R005-002-CONTEXT-BRAIN-TAB

---

## Guardrails
- Do not hallucinate React UI
- Do not rewrite unrelated modules
- Do not break routing
- Do not mutate session state incorrectly


----------------------------

# CURRENT TASK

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
- completion_allowed = false
- execution_commit_status = failed
- 修改文件超出允许范围
- 重复失败同一任务
- 任务完成但无 git diff
- 任务声称 completed 但 commit verification failed

6. Rollback Manifest 必须记录：
- modified files
- git diff files
- task id
- result status
- execution commit status
- suggested rollback command

7. 不允许自动回滚。
只生成回档建议，不执行 destructive 操作。

8. 输出最终 result.json 必须包含：
- task_id
- status
- files_modified
- artifacts
- observer_status

验收标准：
- 能读取 TASK-R007-002A 的 not_applied 失败
- 能读取 TASK-R007-002B 的 commit 检测结果
- 能生成 action timeline
- 能生成 drift report
- 能生成 rollback manifest
- 不修改无关模块

输出：
- result.json
- patch_summary.md
- scripts/observer_flight_recorder.py
- runtime/observer/ACTION_TIMELINE.md
- runtime/observer/LATEST_DRIFT_REPORT.md
- runtime/observer/FILE_CHANGE_HISTORY.json
- runtime/observer/FAILURE_PATTERNS.json
- runtime/observer/ROLLBACK_MANIFEST.json
