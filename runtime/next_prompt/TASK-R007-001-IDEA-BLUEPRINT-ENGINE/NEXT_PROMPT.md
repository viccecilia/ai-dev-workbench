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

执行 TASK-R007-001-IDEA-BLUEPRINT-ENGINE

唯一目标：
构建 Product Factory 的第一层能力：

Idea → Blueprint → MVP → Task Decomposition

-----------------------------------
严格限制
-----------------------------------

1. 不直接生成产品代码
2. 不调用 Codex
3. 不创建 UI
4. 不进入自动 deployment
5. 不修改 R006 系统
6. 不重构 workbench

-----------------------------------
输入
-----------------------------------

支持用户输入：

"I want to build X"

例如：

- I want to build a SaaS CRM
- I want to build a Chrome plugin
- I want to build a local AI tool
- I want to build a marketplace
- I want to build a scheduling platform

-----------------------------------
系统自动输出
-----------------------------------

生成：

runtime/product_factory/

1. PRODUCT_BLUEPRINT.md
2. MVP_SCOPE.md
3. TASK_BREAKDOWN.json
4. PRODUCT_RISK_REPORT.md

-----------------------------------
PRODUCT_BLUEPRINT.md
-----------------------------------

必须包含：

- product name
- product type
- target users
- core problem
- core features
- monetization model
- technical architecture
- database entities

-----------------------------------
MVP_SCOPE.md
-----------------------------------

必须包含：

- v1 must-have
- v1 excluded features
- fastest launch path

-----------------------------------
TASK_BREAKDOWN.json
-----------------------------------

格式：

{
  "phase_1": [],
  "phase_2": [],
  "phase_3": []
}

拆解到可执行 task 粒度

-----------------------------------
PRODUCT_RISK_REPORT.md
-----------------------------------

必须包含：

- technical risks
- operational risks
- overbuilding risks
- fastest validation path

-----------------------------------
测试要求
-----------------------------------

使用 mock input：

"I want to build an AI travel dispatch SaaS"

验证：

4 个文件成功生成

-----------------------------------
输出
-----------------------------------

runtime/results/TASK-R007-001/

1. result.json
2. conclusion.md
3. patch_summary.md
4. test_commands.md

-----------------------------------
禁止
-----------------------------------

不要写 SaaS 产品代码
不要调用 Codex
不要进入 multi-agent swarm
不要自动融资创业幻想

完成后停止
等待 ChatGPT 决策下一轮
