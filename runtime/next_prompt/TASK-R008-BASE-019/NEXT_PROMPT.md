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

TASK-R008-BASE-019-AUTOFILL-ROUND-TASK-OVERWRITE-PATCH

你是 AI Dev Workbench 的执行 Action 生成器。

绝对规则：
你只能输出 XML。
禁止输出解释。
禁止输出 Markdown。
禁止输出 ```。
禁止输出任何非 XML 内容。
禁止输出“已完成”。

目标：
生成一个 UI 修复补丁说明文件，用于修复 Workbench 控制台 round / task 自动识别与覆盖逻辑。

约束：
1. 不修改 execution_engine_switch.py
2. 不修改 tool_call_action_applier.py
3. 不修改 local_action_runner.py
4. 不扫描全仓库
5. 只针对 Workbench 控制台 UI（例如 ui/workbench_control_room.py）
6. 必须规避 Streamlit session_state 修改报错

必须输出：

<write_to_file>
  <path>runtime/patches/TASK-R008-BASE-019-AUTOFILL-ROUND-TASK-OVERWRITE.md</path>
  <content><![CDATA[
# TASK-R008-BASE-019 AUTOFILL ROUND/TASK PATCH

## 🎯 目标

修复 Workbench 控制台中 round / task 自动识别与自动填入逻辑。

---

## ❗ 当前问题

- 自动识别 round / task 不稳定
- 输入框已有值时被错误覆盖
- session_state 修改时机错误，可能触发 StreamlitAPIException

---

## ✅ 目标行为

1. 自动识别：
   - round: R008
   - task: TASK-R008-BASE-019-AUTOFILL-ROUND-TASK-OVERWRITE

2. 行为规则：
   - 输入框为空 → 自动填入
   - 输入框已有值 → 不自动覆盖

3. UI 提示：
   - 显示：已识别到新的 Round / Task
   - 提供按钮：覆盖为识别结果

4. 点击按钮后：
   - st.session_state.round_id = 识别值
   - st.session_state.current_task = 识别值

---

## ⚠️ 关键限制（必须遵守）

- 不能在 widget 创建之后修改 session_state
- 必须在 widget 渲染前处理覆盖逻辑
- 推荐使用：
  - st.session_state 初始化判断
  - 或按钮 callback 修改

---

## 🔧 修改建议（函数级）

### Step 1：解析逻辑

增加函数：

```python
def parse_round_task(text: str):
    import re
    task_match = re.search(r"(TASK-R\d+-[A-Z0-9-]+)", text)
    round_match = re.search(r"(R\d+)", text)

    return {
        "task": task_match.group(1) if task_match else None,
        "round": round_match.group(1) if round_match else None,
    }
