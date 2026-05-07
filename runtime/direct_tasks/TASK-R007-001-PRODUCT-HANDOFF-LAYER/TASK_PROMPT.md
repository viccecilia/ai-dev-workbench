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

不要 examine existing codebase。
不要 file_read runtime/。
不要进入 inspection drift。

当前任务很清楚，不需要扫描现有结构。

直接执行 TASK-R007-001-PRODUCT-HANDOFF-LAYER：

1. 创建目录：
runtime/product_docs/
runtime/product_execution/
runtime/results/TASK-R007-001/

2. 创建 mock product docs：
runtime/product_docs/PRODUCT_BLUEPRINT.md
runtime/product_docs/MVP_SCOPE.md
runtime/product_docs/ROUND_PLAN.md
runtime/product_docs/TASK_TREE.json

3. 新增脚本：
scripts/product_handoff_loader.py

4. 脚本只做：
- 读取 runtime/product_docs/
- 解析 TASK_TREE.json
- 生成 runtime/product_execution/EXECUTION_QUEUE.json
- 生成 runtime/product_execution/CURRENT_PHASE_STATUS.md
- 生成 runtime/product_execution/EXECUTION_READY_REPORT.md

5. 运行：
python scripts/product_handoff_loader.py

6. 验证三个输出文件存在。

7. 生成：
runtime/results/TASK-R007-001/result.json
runtime/results/TASK-R007-001/conclusion.md
runtime/results/TASK-R007-001/patch_summary.md
runtime/results/TASK-R007-001/test_commands.md

禁止：
- 扫描 repo
- 读取 runtime/ 目录结构
- 自动生成产品
- 调用 Codex
- 修改 R006 核心系统

直接执行。
