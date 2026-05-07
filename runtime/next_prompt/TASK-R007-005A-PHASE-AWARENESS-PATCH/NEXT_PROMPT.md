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

TASK-R007-005A-PHASE-AWARENESS-PATCH

目标：
修复 Self-Improvement Layer 输出中 phase/round 错误显示为 R006 的问题。

允许修改：
- scripts/self_improvement_analyzer.py
- runtime/self_improvement/result.json
- runtime/self_improvement/SYSTEM_EVOLUTION_REPORT.md
- patch_summary.md

禁止修改：
- queue core
- validator core
- context brain
- governance core
- product code
- UI
- database schema

必须实现：
1. phase / round 不允许硬编码为 R006
2. 优先读取当前 runtime / blueprint / goal_state 中的真实阶段
3. 当前应识别为 R007
4. 重新生成 self_improvement 输出
5. result.json 中应显示：
   "phase": "R007"
   或
   "round": "R007"

验收标准：
- 不再出现 R006 Governance Layer
- 不重写 self improvement analyzer
- 不修改核心系统
- 只修 phase awareness

输出：
- result.json
- patch_summary.md
