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

# TASK-R009-002-AUTO-LOOP-STATEFUL-INTEGRATION

## 目标

把 scripts/auto_loop.py 从无状态 task_queue.txt 模式，升级为 stateful_queue.json 驱动模式。

当前已有：
- scripts/queue_state_manager.py
- runtime/task_queue/stateful_queue.json
- scripts/execution_engine_switch.py
- runtime/execution_engine/<TASK_ID>/execution_engine_result.json

本任务只做状态队列集成，不做新 UI，不改底层执行器，不改 LLM 调用逻辑。

---

## 必须实现

### 1. auto_loop.py 不再以 task_queue.txt 作为主入口

允许保留兼容逻辑，但主流程必须改为：

```text
读取 runtime/task_queue/stateful_queue.json
选择第一个 pending task
标记为 running
调用 execution_engine_switch.py 执行
读取 execution_engine_result.json
根据结果更新 task 状态
