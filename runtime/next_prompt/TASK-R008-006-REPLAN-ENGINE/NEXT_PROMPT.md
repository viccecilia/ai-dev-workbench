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

TASK-R008-006-REPLAN-ENGINE

目标：
在 Capability Boundary Detector 触发后，
让 Workbench 自动选择并执行一个 replan 方案，
而不是仅输出 REPLAN_OPTIONS.md。

必须实现：

1. 读取：
runtime/boundary/REPLAN_OPTIONS.md

2. 自动选择一个方案：
基于 boundary_type：
- inspection_drift → 优先“限制范围 / 直接 patch”
- execution_stagnation → 优先“换执行策略”
- fake_execution_attempt → 优先“fail fast / 重跑 execution”
- retry_loop → 优先“换实现方式”

3. 生成：
runtime/replan/REPLAN_DECISION.json

{
  "selected_option": "...",
  "reason": "...",
  "new_strategy": "...",
  "adjusted_task": "...",
  "retry": true
}

4. 修改当前执行行为：
- 不回到原任务原策略
- 使用新 strategy 重新执行

5. 记录：
runtime/replan/REPLAN_EXECUTION_LOG.md

6. 与 orchestrator 集成：
当 boundary_detected = true 时：
→ 不直接退出
→ 进入 replan flow（一次）

7. 限制：
最多 1 次 replan
如果仍失败 → human escalation

禁止：
- 忽略 boundary
- fallback 造成功
- 无限 replan 循环
