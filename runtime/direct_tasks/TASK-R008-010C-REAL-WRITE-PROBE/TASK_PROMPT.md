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

TASK-R008-010C-REAL-WRITE-PROBE

目标：
验证系统是否具备真实文件写入能力（创建、覆盖、可见）。

禁止：
- 只输出代码
- 只写说明
- 模拟执行
- 不落地文件

----------------------------------

必须执行：

Step 1：列出当前 artifacts 目录

运行：
dir runtime\artifacts

输出完整列表

----------------------------------

Step 2：创建新文件

执行：
python -c "open('runtime/artifacts/test_real_write_001.txt','w').write('REAL_TEST_001')"

----------------------------------

Step 3：验证文件存在

运行：
dir runtime\artifacts

必须能看到：
test_real_write_001.txt

----------------------------------

Step 4：读取内容

运行：
type runtime\artifacts\test_real_write_001.txt

必须输出：
REAL_TEST_001

----------------------------------

Step 5：覆盖写

执行：
python -c "open('runtime/artifacts/test_real_write_001.txt','w').write('REAL_TEST_OVERWRITE')"

----------------------------------

Step 6：再次读取

运行：
type runtime\artifacts\test_real_write_001.txt

必须输出：
REAL_TEST_OVERWRITE

----------------------------------

Step 7：调用 ExecutionEngine

执行：
python -c "from runtime.execution_engine import ExecutionEngine; ExecutionEngine().execute({'id':'probe-001'})"

----------------------------------

Step 8：验证执行产物

运行：
dir runtime\artifacts

必须出现：
probe-001_output.txt

----------------------------------

Step 9：读取执行产物

运行：
type runtime\artifacts\probe-001_output.txt

----------------------------------

最终输出：

1. 所有 dir 输出
2. 所有 type 输出
3. 明确标注：
   - 文件是否真实创建 ✔/✘
   - 内容是否正确 ✔/✘
   - 覆盖是否成功 ✔/✘
   - ExecutionEngine 是否写文件 ✔/✘

----------------------------------

失败判定：

任意一步不成立：

→ 标记：

{
  "write_capability": "failed",
  "reason": "real_write_not_verified"
}
