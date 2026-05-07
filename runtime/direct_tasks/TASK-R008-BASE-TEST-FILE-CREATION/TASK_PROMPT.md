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

TASK-R008-BASE-TEST-FILE-CREATION

目标：
验证 Workbench 能真实创建文件夹和多种类型文件。

必须执行（严格按步骤）：

1. 创建目录：

runtime/test_creation/

（如果不存在必须自动创建）

---

2. 创建以下3个文件：

A. runtime/test_creation/test_file.py
内容：
OK

B. runtime/test_creation/test_file.json
内容：
{"status": "OK"}

C. runtime/test_creation/test_file.md
内容：
OK

---

3. 所有写入必须通过：

scripts/local_action_runner.py write_file

禁止：
- 直接写文件
- 只打印成功
- 不调用 runner

---

4. 执行完成后必须验证：

逐个检查：

- 文件是否存在
- 文件内容是否正确

---

5. 输出：

runtime/action_apply/TEST_CREATION_RESULT.json

格式：

{
  "folder_created": true,
  "files": [
    {"path": "...", "exists": true, "content_ok": true}
  ]
}

---

验收标准：

必须能在本地执行：

type runtime\test_creation\test_file.py
type runtime\test_creation\test_file.json
type runtime\test_creation\test_file.md

输出分别为：

OK
{"status": "OK"}
OK
