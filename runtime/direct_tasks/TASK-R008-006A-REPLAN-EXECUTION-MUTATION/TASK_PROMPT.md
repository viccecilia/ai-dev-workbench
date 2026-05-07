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

TASK-R008-006A-REPLAN-EXECUTION-MUTATION

目标：
让 Replan Engine 的决策真正影响后续 execution，而不是仅记录。

必须实现：

1. Orchestrator 集成：

当 boundary_detected = true 时：

→ 调用 replan_engine
→ 获取：

{
  "adjusted_task": "...",
  "new_strategy": "..."
}

---

2. 修改 execution 行为：

A. task 替换：
原 task → adjusted_task

B. strategy 注入：
ExecutionEngine.execute(task, strategy=...)

---

3. ExecutionEngine 必须支持：

execute(task_id, strategy)

例如：

strategy = "direct_patch"
→ 只修改指定文件

strategy = "alternative_execution"
→ 走不同逻辑

strategy = "rerun_execution"
→ 强制重新执行

---

4. 禁止：

- replan 只写文件
- replan 不影响 execution
- 忽略 adjusted_task

---

5. REPLAN_EXECUTION_LOG.md 必须追加：

- 原 task
- 新 task
- 原 strategy
- 新 strategy
- execution outcome

---

验收标准：

replan 后：
execution 路径必须变化
而不是重复原失败路径
