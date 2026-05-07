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

TASK-R008-BASE-015-API-RESPONSE-FINAL-ACTION-FIX

目标：
修复 Workbench 的 execution_engine_switch 写入逻辑。

问题：
当前 API_RESPONSE.md 保存的是中间 action：
<read_file>...</read_file>

但 Workbench 最终反馈里已经出现了：
<write_to_file>...</write_to_file>

要求：
1. API_RESPONSE.md 必须保存最终 AI 输出的可执行 XML Action
2. 不能保存中间 read_file 指令
3. 如果最终输出没有 <write_to_file>，execution_engine_result.json 必须标记 failed
4. applied_actions=0 时，不允许标记任务完成
5. 不修改 runner
6. 不修改架构

验收：
运行 test123 任务后，API_RESPONSE.md 中必须是：

<write_to_file>
  <path>scripts/test123.py</path>
  <content><![CDATA[
print("test123 from strict xml task")
]]></content>
</write_to_file>

然后自动生成：
scripts/test123.py
