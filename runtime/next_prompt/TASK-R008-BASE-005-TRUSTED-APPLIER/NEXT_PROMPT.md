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

TASK-R008-BASE-005-TRUSTED-APPLIER

目标：
让 tool_call_action_applier 的结果 100% 可信，不再出现“假写入”。

必须实现：

1. 每次 write_file 后：

必须验证：
- os.path.exists(path)
- os.path.getsize(path) > 0

否则：
- 计入 failed_actions
- 不加入 written_files

---

2. ACTION_APPLY_RESULT.json 增加字段：

{
  "verified_writes": [],
  "verification_failed": []
}

---

3. 控制台输出必须区分：

[WRITE OK] + [VERIFY OK]
[WRITE OK] + [VERIFY FAIL]

---

4. 禁止：

- 只看 returncode
- 不验证文件
- 统计虚假成功

---

5. 测试：

用一个非法路径：

<write_to_file>
<path>scripts/forbidden_test.py</path>
<content>FAIL_TEST</content>
</write_to_file>

必须输出：
verification_failed

---

验收标准：

✔ 所有 written_files 都真实存在  
✔ verification_failed 能正确捕获失败  
✔ 不再出现“报告成功但文件不存在”
