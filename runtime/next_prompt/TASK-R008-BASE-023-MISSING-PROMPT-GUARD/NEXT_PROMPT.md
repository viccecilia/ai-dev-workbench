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

TASK-R008-BASE-023-MISSING-PROMPT-GUARD

You are AI Dev Workbench Action Generator.

STRICT RULES:
- Output XML only
- No explanation
- No markdown
- No code fences
- No extra text
- Do not say done

Goal:
Patch execution_engine_switch.py to prevent crash when NEXT_PROMPT.md is missing.

Constraints:
- Only modify scripts/execution_engine_switch.py
- Do not modify other files
- Do not change architecture
- Minimal patch only
- Preserve existing behavior

Required behavior:
- When NEXT_PROMPT.md is missing:
  - Do NOT raise FileNotFoundError
  - Write execution_engine_result.json with:
    status = "blocked_missing_prompt"
    action_applied = false
  - Print a clear message
  - Exit gracefully

Patch instructions:

<write_to_file>
  <path>runtime/patches/TASK-R008-BASE-023-MISSING-PROMPT-GUARD.md</path>
  <content><![CDATA[
# PATCH: MISSING PROMPT GUARD

## Target
scripts/execution_engine_switch.py

## Problem
Current code crashes when NEXT_PROMPT.md is missing:

FileNotFoundError: runtime/next_prompt/<task>/NEXT_PROMPT.md

## Fix

### Step 1: modify read_text call

Locate:

prompt = read_text(pp)

Replace with:

if not pp.exists():
    result = {
        "schema_version": "r003_1b",
        "task": task,
        "engine": engine,
        "mode": mode,
        "status": "blocked_missing_prompt",
        "created_at": now(),
        "response_path": "",
        "raw_response_path": "",
        "next_action": "provide_prompt_and_retry",
        "action_applied": False,
        "action_apply_failed": False,
        "action_apply_detected_actions": 0,
        "action_apply_applied_actions": 0,
        "action_apply_failed_actions": 0
    }

    result_path = Path(f"runtime/execution_engine/{task}/execution_engine_result.json")
    result_path.parent.mkdir(parents=True, exist_ok=True)
    result_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"[BLOCKED] Missing NEXT_PROMPT.md for task: {task}")
    sys.exit(0)

prompt = read_text(pp)

## Expected Behavior

Before:
→ crash

After:
→ no crash
→ execution_engine_result.json written
→ status = blocked_missing_prompt

]]></content>
</write_to_file>
