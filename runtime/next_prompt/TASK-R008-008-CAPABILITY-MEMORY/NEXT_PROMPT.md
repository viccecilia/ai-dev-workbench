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

目标：
将 Capability Memory 接入 Replan Engine，让历史成功策略真正影响下一次 replan 决策。

允许修改：
- runtime/capability/capability_memory.py
- replan_engine.py

禁止修改：
- orchestrator
- execution_engine
- product code
- UI
- database schema

必须实现：

1. 修改 suggest_strategy

从：

suggest_strategy(failure_type, strategy)

改为：

suggest_strategy(failure_type)

逻辑：
- 查找 pattern 以 "{failure_type} +" 开头的成功记录
- 优先返回 confidence 最高的 strategy
- 如果 confidence 相同，返回 usage_count 最高的 strategy
- 没命中返回 None

---

2. 修改 replan_engine.py

在选择 strategy 前：

memory_strategy = suggest_strategy(failure_type)

if memory_strategy:
    优先使用 memory_strategy
else:
    使用默认 replan 规则

---

3. replan 成功后：

调用：

record_success(failure_type, strategy)

---

4. 禁止：
- 复杂 AI 推理
- 多层 memory 系统
- 新增数据库
- 修改其他核心模块

---

验收标准：

第一次：
failure_type = "artifact_missing"
默认策略 direct_patch

成功后：
record_success("artifact_missing", "direct_patch")

第二次：
failure_type = "artifact_missing"
suggest_strategy("artifact_missing")
必须返回：
"direct_patch"

输出：
- patch_summary.md
- 更新后的 capability_memory.py
- 更新后的 replan_engine.py
