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

TASK-R008-BASE-008-AUTO-APPLY-AFTER-API-RESPONSE

目标：
让 Workbench 在保存 API_RESPONSE.md 后，自动调用 tool_call_action_applier.py，把 AI 输出的 <write_to_file> 动作真实落地。

只允许检查/修改：
- scripts/codex_execution_artifact_service.py
- scripts/codex_result_service.py
- scripts/execution_engine_switch.py

必须执行：

1. 定位 API_RESPONSE.md 写入位置：
找出：
- 哪个文件
- 哪个函数
- api_response_path 变量或等价路径

2. 在 API_RESPONSE.md 写入完成后立刻调用：

subprocess.run([
    sys.executable,
    "scripts/tool_call_action_applier.py",
    "--source",
    str(api_response_path)
], capture_output=True, text=True)

3. 调用后读取：

runtime/action_apply/ACTION_APPLY_RESULT.json

4. 将结果写回当前任务的 execution/result json：

必须包含：
- action_applier_called: true
- action_apply_detected_actions
- action_apply_applied_actions
- action_apply_failed_actions
- action_applied: true/false
- action_apply_failed: true/false

5. 如果 applier 调用失败：
不能假成功。
必须记录：
- action_applier_called: true
- action_apply_failed: true
- action_apply_error

6. 验收测试：

让 AI_RESPONSE / API_RESPONSE.md 中包含：

<write_to_file>
<path>runtime/artifacts/auto_apply_probe.txt</path>
<content>AUTO_APPLY_OK</content>
</write_to_file>

保存 API_RESPONSE.md 后，不手动运行 applier。

必须自动生成：

runtime/artifacts/auto_apply_probe.txt

内容必须是：

AUTO_APPLY_OK

7. 禁止：
- 只保存 API_RESPONSE.md
- 不调用 applier
- 只输出代码不 patch
- 手动运行 applier 伪造验收
- 修改无关文件
