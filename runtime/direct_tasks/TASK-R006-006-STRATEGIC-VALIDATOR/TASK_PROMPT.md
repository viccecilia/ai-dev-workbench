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

执行 TASK-R006-008A-SCANNER-NEUTRALITY-FIX

唯一目标：
让 scan_codex_results.py 保持战略中立。

当前问题：
scanner 自动写：
"Proceed to R007 Product Factory"

这是错误的。

scanner 只能聚合 executor 输出，
不能自主决定进入新阶段。

修改：

1.
将 latest_result.json 中：

next_recommendation

改为：

executor_recommendation

2.
如果 executor 未提供 recommendation：

默认：

"Awaiting ChatGPT strategic decision"

3.
修改 markdown feedback 同步字段名称

4.
更新 TASK-R006-008 result 文件

不要修改其他逻辑
不要进入 R007
