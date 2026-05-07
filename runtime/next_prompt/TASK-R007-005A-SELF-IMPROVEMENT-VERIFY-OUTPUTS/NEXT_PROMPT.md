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

继续执行，但请修正验收文件名。

不要检查 analysis.json / recommendations.json。

必须检查并生成以下文件：

- runtime/self_improvement/FAILURE_TRENDS.json
- runtime/self_improvement/MODEL_SCOREBOARD.json
- runtime/self_improvement/PROMPT_OPTIMIZATION.md
- runtime/self_improvement/SKILL_PROMOTION.md
- runtime/self_improvement/SYSTEM_EVOLUTION_REPORT.md
- runtime/self_improvement/result.json
- patch_summary.md

要求：
1. 运行 scripts/self_improvement_analyzer.py
2. 检查上述文件是否真实存在
3. 如果 result.json 缺失，补齐
4. 如果 patch_summary.md 缺失，补齐
5. 明确说明这些分析基于真实 runtime 数据还是测试样本数据
6. 不要重写 analyzer
7. 不要修改核心系统

最终输出完整 result.json 内容和 patch_summary.md 内容。
