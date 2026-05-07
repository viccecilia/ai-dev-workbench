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

TASK-R007-005-SELF-IMPROVEMENT-LAYER

目标：
构建 Workbench Self-Improvement Layer，让系统能够基于历史执行记录自动分析失败趋势、模型表现、prompt优化建议、技能晋升建议，并输出系统进化报告。

允许修改：
- scripts/
- runtime/self_improvement/
- runtime/retry/
- runtime/observer/
- runtime/feedback/
- runtime/execution_commit/
- runtime/validation/

允许读取：
- worktrees/task-*/result.json

禁止修改：
- queue core
- validator core
- memory/context brain core
- governance core
- product业务代码
- UI页面代码
- 数据库 schema
- blueprint 主文件

必须实现：

1. 新增：
scripts/self_improvement_analyzer.py

2. 新增目录：
runtime/self_improvement/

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
- runtime/self_improvement/MODEL_SCOREBOARD.json
- runtime/self_improvement/PROMPT_OPTIMIZATION.md
- runtime/self_improvement/SKILL_PROMOTION.md
- runtime/self_improvement/SYSTEM_EVOLUTION_REPORT.md

5. 必须分析：
- 高频失败类型
- 重复 drift 类型
- 哪些任务最容易失败
- 哪些任务没有真实文件修改
- retry 成功率
- commit 成功率
- 哪些失败应沉淀为 lesson
- 哪些能力应升级为 active skill
- 哪些 prompt 应加入 governance
- 哪些情况应直接 human escalation

6. 只允许输出建议：
禁止自动修改：
- memory
- governance
- blueprint
- skill registry

7. 最终必须输出：
runtime/self_improvement/result.json

格式至少包含：

{
  "task_id": "TASK-R007-005-SELF-IMPROVEMENT-LAYER",
  "status": "completed",
  "self_improvement_status": "generated",
  "artifacts": {...},
  "recommended_next_actions": [...]
}

验收标准：
- 真正读取历史 runtime 数据
- 真正生成全部 self_improvement 文件
- 不允许只输出方案文档
- 不允许假完成
- 不允许修改核心系统

输出：
- result.json
- patch_summary.md
- scripts/self_improvement_analyzer.py
- runtime/self_improvement/*
