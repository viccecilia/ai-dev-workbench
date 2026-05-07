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

TASK-R008-BASE-026-AUTO-LOOP-CLOSURE

You are AI Dev Workbench Action Generator.

STRICT RULES:
- Output XML only
- No explanation
- No markdown
- No code fences
- No extra text

Goal:
Create a closure summary for R008 Auto Loop stage.

Requirements:
- Create file:
  runtime/context/R008_AUTO_LOOP_CLOSURE.md

Content must include:
- System capabilities
- Execution pipeline
- Completed modules
- Fixed issues
- Current architecture
- Next phase plan

Output:

<write_to_file>
  <path>runtime/context/R008_AUTO_LOOP_CLOSURE.md</path>
  <content><![CDATA[
# R008 AUTO LOOP CLOSURE

## 1. Current Capabilities

- AI can generate executable XML actions
- tool_call_action_applier applies actions to filesystem
- local_action_runner performs real execution (file write)
- execution_engine_result.json tracks execution state
- ACTION_APPLY_RESULT.json tracks action-level results
- Blackbox logger records execution history
- UI can parse and auto-detect TASK / ROUND
- User can override detected values
- auto_loop.py enables sequential task execution

---

## 2. Execution Pipeline

LLM
→ API_RESPONSE.md
→ tool_call_action_applier
→ local_action_runner
→ filesystem
→ ACTION_APPLY_RESULT.json
→ execution_engine_result.json
→ blackbox_logger
→ BLACKBOX_LOG.jsonl

---

## 3. Completed Modules

- Execution Engine (execution_engine_switch.py)
- Action Applier (tool_call_action_applier.py)
- Local Runner (local_action_runner.py)
- Blackbox Logger (blackbox_logger.py)
- UI Control Panel (workbench_control_room.py)
- Task Parser (TASK-Rxxx detection)
- Auto Loop Runner (auto_loop.py)

---

## 4. Fixed Issues

- AI output not executing → fixed via XML action pipeline
- Files not created → fixed via local_action_runner
- Missing prompt crash → guarded (blocked_missing_prompt)
- TASK detection incorrect → fixed regex parser
- UI auto-fill overwrite issue → fixed with controlled overwrite
- CDATA parsing issue → fixed in action_applier
- Manual execution limitation → solved via auto_loop

---

## 5. Current Architecture

System is now:

Semi-Automated Execution System

Characteristics:

- Deterministic execution (no hallucinated "done")
- File system is source of truth
- Execution is observable (blackbox)
- Tasks can be queued and executed sequentially
- Human-in-the-loop control via UI

---

## 6. Limitations

- No automatic task generation
- No task dependency graph
- No retry / recovery loop
- No intelligent task selection
- No self-healing mechanism

---

## 7. Next Phase (R009)

Focus:

- Auto Recovery (missing prompt → generate → retry)
- Task Queue Management (stateful queue)
- Dependency-aware execution
- Intelligent task selection (AI decides next task)
- Continuous loop (daemon mode)

---

## 8. Summary

System has successfully evolved from:

"AI chat assistant"

to:

"Executable AI development pipeline"

R008 marks the transition point where:

- AI instructions → real system changes
- Execution is automated and verifiable
- System behavior is traceable and replayable

Next step is to enable:

Autonomous execution and decision-making.

]]></content>
</write_to_file>
