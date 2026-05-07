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
