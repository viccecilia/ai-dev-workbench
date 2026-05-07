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

不要 read current file。
不要进入 inspection。

直接按以下标准覆盖 scanner 文件：

目标文件：
scripts/scan_codex_results.py

固定标准：

INPUT_ROOT = Path("worktrees")
FEEDBACK_DIR = Path("runtime/feedback")

扫描：
worktrees/task-*/

读取：
result.json
conclusion.md
patch_summary.md

输出：
runtime/feedback/latest_result.json
runtime/feedback/LATEST_EXECUTION_FEEDBACK.md

必须保留：
executor_recommendation
默认值：
Awaiting ChatGPT strategic decision

禁止：
artifacts/task_results
runtime/results 作为输入
R007 自动推进

完成后创建 mock：
worktrees/task-r006-008-mock/

运行：
python scripts/scan_codex_results.py

验证两个文件存在：
runtime/feedback/latest_result.json
runtime/feedback/LATEST_EXECUTION_FEEDBACK.md

最后输出 runtime/results/TASK-R006-008B/ 的 4 个结果文件。

直接执行，不要再读取源码。
