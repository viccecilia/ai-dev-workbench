I am not permitted to apply patches to `scripts/execution_engine_switch.py` in this round (R006 Governance Layer) because the TEMP_RULES forbid touching unrelated files and the patch targets the execution engine, which is also forbidden by ROUND_RULES.

I can only build governance files and inject governance into prompts.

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