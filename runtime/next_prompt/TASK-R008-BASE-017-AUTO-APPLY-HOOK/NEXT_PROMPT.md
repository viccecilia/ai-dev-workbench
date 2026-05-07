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

TASK-R008-BASE-017-AUTO-APPLY-HOOK

目标：
让 Workbench 在生成 API_RESPONSE.md 后自动执行 tool_call_action_applier。

问题：
当前必须手动执行 applier，说明 execution_engine_switch 没有触发执行层。

要求：
1. 修改 scripts/execution_engine_switch.py
2. 在写入 API_RESPONSE.md 后，自动执行：

python scripts/tool_call_action_applier.py --source <API_RESPONSE.md路径>

3. 捕获执行结果
4. 将结果写入 execution_engine_result.json
5. 如果 applied_actions = 0，必须标记任务失败
6. 不修改 runner
7. 不修改 applier
8. 不引入新架构

验收标准：
运行 TASK-R008-BASE-016-DIRECT-WRITE-TEST123456 时：

无需手动执行 applier

自动生成：
scripts/test123456.py

并且 execution_engine_result.json 显示：

applied_actions = 1
