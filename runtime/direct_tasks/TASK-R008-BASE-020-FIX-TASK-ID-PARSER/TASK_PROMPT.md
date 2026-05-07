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

TASK-R008-BASE-020-FIX-TASK-ID-PARSER

你是 AI Dev Workbench 的执行 Action 生成器。

绝对规则：
你只能输出 XML。
禁止解释。
禁止 Markdown。
禁止代码块。
禁止任何非 XML 内容。
禁止“已完成”。

目标：
生成任务 ID 识别规则修复说明文件。

必须输出：

<write_to_file>
  <path>runtime/patches/TASK-R008-BASE-020-FIX-TASK-ID-PARSER.md</path>
  <content><![CDATA[
# TASK-R008-BASE-020 FIX TASK ID PARSER

## 问题

Workbench 控制台自动识别 task 时，把：

TASK-R008-BASE-019-AUTOFILL-ROUND-TASK-OVERWRITE

错误识别为：

ASK-R008-BASE-019

## 正确规则

必须完整识别：

TASK-R008-BASE-019-AUTOFILL-ROUND-TASK-OVERWRITE

不能识别成：

ASK-R008-BASE-019
TASK-R008-BASE-019
R008-BASE-019

## 推荐函数

def parse_round_task(text: str):
    import re

    current_task_section = text.split("# CURRENT TASK")[-1] if "# CURRENT TASK" in text else text

    task_match = re.search(
        r"\b(TASK-R\d{3}(?:-[A-Z0-9]+)+)\b",
        current_task_section
    )

    task = task_match.group(1) if task_match else ""

    round_match = re.search(r"\bR\d{3}\b", task or current_task_section)
    round_id = round_match.group(0) if round_match else ""

    return {
        "round": round_id,
        "task": task,
    }

## 验收

输入：

# CURRENT TASK

TASK-R008-BASE-020-FIX-TASK-ID-PARSER

输出：

round = R008
task = TASK-R008-BASE-020-FIX-TASK-ID-PARSER
]]></content>
</write_to_file>
