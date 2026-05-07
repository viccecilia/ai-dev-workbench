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

TASK-R007-002B-EXECUTION-COMMIT-RELIABILITY

目标：
建立 Execution Commit Reliability Layer，确保执行器不是只输出补丁建议，而是真的修改了 repo 文件。

允许修改：
- scripts/
- runtime/execution_commit/
- Workbench 执行结果扫描相关文件

禁止修改：
- queue engine 核心逻辑
- validator 核心规则
- memory/context brain
- 产品业务代码
- UI 页面代码

必须实现：

1. 新增执行提交检测目录：
runtime/execution_commit/

2. 每次任务执行后生成：
- runtime/execution_commit/COMMIT_STATUS.json
- runtime/execution_commit/PATCH_APPLY_REPORT.md
- runtime/execution_commit/FILE_WRITE_AUDIT.json

3. 检测以下失败信号：
- not_applied
- unable to patch
- repository file access unavailable
- no files modified
- files_modified = []

4. 如果 result.json 出现上述信号，必须判定：
execution_commit_status = failed

5. 必须验证：
- 是否有 files_modified
- 是否有 git diff
- 目标文件 hash 是否变化

6. 如果没有真实文件变化，不允许标记任务 completed。

验收标准：
- 能识别 TASK-R007-002A 这种 not_applied 结果
- 能输出 failed commit status
- 能写明失败原因
- 不修改无关模块

输出：
- result.json
- patch_summary.md
- runtime/execution_commit/COMMIT_STATUS.json
- runtime/execution_commit/PATCH_APPLY_REPORT.md
- runtime/execution_commit/FILE_WRITE_AUDIT.json
