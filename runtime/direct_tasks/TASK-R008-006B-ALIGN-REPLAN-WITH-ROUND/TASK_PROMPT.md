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

停止。

禁止执行任何全盘扫描命令：
- find /
- find .（无路径限制）
- grep -R 全仓库

本轮目标非常明确，不需要搜索项目结构。

你必须只操作以下文件（已知）：

- replan_engine.py
- execution_engine.py
- orchestrator_engine.py

本轮目标：

1. 删除：
   - tasks/*.json 依赖
   - task loader
   - 模拟 execution message

2. 修改：
   ExecutionEngine.execute(task, strategy)
   → task 必须来自 runtime/round/TASK_GRAPH.json

3. strategy 只允许：
   - direct_patch
   - rerun_execution
   - simplify_scope
   - abort

4. execution 必须产生真实文件：
   runtime/artifacts/*

5. replan 后必须影响：
   - task（简化/修改）
   - strategy（切换）

禁止：
- 再扫描仓库
- 写新的系统结构
- 增加复杂逻辑
- 写“模拟执行结果”

现在直接开始 patch。
