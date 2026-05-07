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

TASK-R008-BASE-004-FIX-ACTION-RUNNER-SCOPE-AND-VERIFY

目标：
修复 local_action_runner 写入白名单和 applier 假阳性问题。

必须修改：
- scripts/local_action_runner.py
- scripts/tool_call_action_applier.py

1. local_action_runner.py：
在 ALLOWED_EXACT 中新增允许写入：
- scripts/tool_call_action_applier.py
- scripts/test_tool_call_action_applier.py
- scripts/test_local_action_runner_write.py

禁止：
- 开放整个 scripts/
- 放开敏感路径限制

2. tool_call_action_applier.py：
每次调用 local_action_runner 写文件后，必须验证：
- 目标文件真实存在
- 文件内容非空

如果不存在：
- failed_actions +1
- 不加入 written_files

3. 重新测试：
python scripts\local_action_runner.py write_file scripts/test_local_action_runner_write.py TEST_WRITE_TO_SCRIPTS
type scripts\test_local_action_runner_write.py

4. 再跑：
python scripts\test_tool_call_action_applier.py

验收：
- scripts/test_local_action_runner_write.py 能被写入
- applier 不再假阳性
