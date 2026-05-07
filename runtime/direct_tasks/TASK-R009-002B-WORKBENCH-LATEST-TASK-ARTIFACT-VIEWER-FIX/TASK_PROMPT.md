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

# TASK-R009-002B-WORKBENCH-LATEST-TASK-ARTIFACT-VIEWER-FIX

## 目标

修复 ui/workbench_control_room.py 的任务读取与产物查看逻辑。

当前问题：
1. 左侧当前任务不能自动读取 runtime/execution_engine/latest_task.txt
2. 运行任务后，产物查看页不能自动显示最近任务目录下的 md/json 文件
3. 最近一次运行有 execution_engine_result.json、API_RESPONSE.md、ACTION_APPLY_RESULT.json，但 UI 显示暂无文件

---

## 必须实现

### 1. 新增/修复 latest_task 读取函数

在 ui/workbench_control_room.py 中新增：

```python
def read_latest_task_id(workspace_root: Path) -> str:
    latest_path = workspace_root / "runtime" / "execution_engine" / "latest_task.txt"
    if latest_path.exists():
        value = latest_path.read_text(encoding="utf-8", errors="ignore").strip()
        if value:
            return value.lstrip("#").strip()
    return ""
