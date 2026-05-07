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

TASK-R008-010A-FIX-MISSING-RUNTIME-FILES

目标：
确认并真实创建缺失的 runtime 执行文件。

必须执行：
1. 检查：
- runtime/execution_engine.py
- runtime/validators/execution_validator.py
- runtime/validators/

2. 如果不存在，必须真实创建：
- runtime/execution_engine.py
- runtime/validators/__init__.py
- runtime/validators/execution_validator.py

3. 注意：
runtime/execution_engine/ 当前是目录，不要删除。
新建文件 runtime/execution_engine.py 不冲突。

4. 创建后必须运行：
python -c "from runtime.execution_engine import ExecutionEngine; print('OK')"
python -c "from runtime.validators.execution_validator import ExecutionValidator; print('OK')"

5. 必须生成：
runtime/artifacts/test_write.txt
内容：
REAL_WRITE_OK

6. 最后必须贴出：
- Test-Path 检查结果
- import 测试结果
- test_write.txt 内容

禁止：
- 只输出代码
- 只写说明
- 不落地文件
