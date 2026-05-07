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

继续执行，不要停在扫描。

必须下一步做：

1. 把扫描到的所有文件逐个执行：

python scripts/tool_call_action_applier.py --source <API_RESPONSE.md路径>

2. 每执行一个，读取：

runtime/action_apply/ACTION_APPLY_RESULT.json

并汇总到：

runtime/action_apply/BACKFILL_RESULT.json

3. BACKFILL_RESULT.json 必须包含：

{
  "scanned_files": [],
  "total_detected_actions": 0,
  "total_applied_actions": 0,
  "total_failed_actions": 0,
  "written_files": [],
  "failed_sources": []
}

4. 如果某个 API_RESPONSE.md 没有 <write_to_file>，也要记录 detected_actions = 0。

5. 最后执行目录检查：

dir runtime\artifacts
dir runtime\action_apply
dir runtime\capability
dir runtime\boundary
dir runtime\replan
dir runtime\round

6. 最终输出：
- 扫描到几个 API_RESPONSE.md
- 每个文件 detected/applied/failed 数量
- 总计写入了哪些文件
- 哪些目标目录已出现
- 哪些目录仍缺失

禁止：
- 只列文件不执行
- 只写总结不跑 applier
- 手写 BACKFILL_RESULT 假结果    


OK继续
