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

TASK-R008-002-UNIFIED-RUNTIME-KERNEL

目标：
构建 Workbench Unified Runtime Kernel，
让 orchestrator 真正有可调用的 execution infrastructure。

必须实现：

1. scripts/execution_engine.py
统一：
- codex execution
- deepseek execution
- openai execution routing

2. runtime/validator/
统一 validator interface

3. runtime/execution_commit/
统一 commit verification interface

4. runtime/observer/
统一 observer interface

5. runtime/retry/
统一 retry interface

6. 所有模块必须提供：
- class
- execute()/validate()/observe()/retry() 等标准方法

7. 输出：
runtime/kernel/KERNEL_STATUS.json

必须包含：

{
  "execution_engine": true,
  "validator": true,
  "execution_commit": true,
  "observer": true,
  "retry": true,
  "kernel_ready": true
}

禁止：
- 修改 product code
- 修改 UI
- 修改 database
- 修改 orchestrator architecture
