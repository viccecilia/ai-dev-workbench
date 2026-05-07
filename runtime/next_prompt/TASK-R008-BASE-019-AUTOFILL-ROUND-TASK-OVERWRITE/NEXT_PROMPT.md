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

TASK-R008-BASE-019-AUTOFILL-ROUND-TASK-OVERWRITE

目标：
修复 Workbench 控制台中 round / task 自动识别与自动填入逻辑。

问题：
当前自动识别 round 和 task 标题不好使。
希望支持：
1. 自动识别当前 prompt 或任务内容中的 round / task 信息
2. 如果输入框为空，可以自动填入
3. 如果输入框已有内容，不要自动静默覆盖
4. 提供一个明确按钮：点击后覆盖当前输入框内容
5. 点击覆盖后，将识别到的 round / task 写入对应输入框
6. 不修改执行引擎
7. 不修改 applier
8. 不修改 runner
9. 不改数据库
10. 只修改 Workbench 控制台相关 UI / 表单逻辑

建议行为：
- 识别到：
  round = R008
  task = TASK-R008-BASE-019-AUTOFILL-ROUND-TASK-OVERWRITE

- 如果当前输入为空：
  自动填入

- 如果当前输入已有内容：
  显示提示：
  “已识别到新的 Round / Task，可点击覆盖”

- 按钮：
  “覆盖为识别结果”

点击后：
- st.session_state.round_id = 识别出的 round
- st.session_state.current_task = 识别出的 task

注意：
必须避免 Streamlit 报错：
不要在 widget 创建之后修改同一个 session_state key。
如果需要覆盖，应在按钮点击回调或 widget 渲染之前完成 session_state 修改。

验收标准：
1. 粘贴包含 TASK-R008-BASE-019-AUTOFILL-ROUND-TASK-OVERWRITE 的任务词后，可以识别 task
2. 可以识别 round = R008
3. 输入框为空时可自动填入
4. 输入框已有内容时不会自动覆盖
5. 点击“覆盖为识别结果”后才覆盖
6. 不出现 StreamlitAPIException
