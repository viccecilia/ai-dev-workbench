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

TASK-R008-BASE-022-BLACKBOX-LOGGER

You are AI Dev Workbench Action Generator.

STRICT RULES:
- Output XML only
- No explanation
- No markdown
- No code fences
- No extra text
- Do not say done

Goal:
Create a minimal Blackbox logger script.

Requirements:
- Create file: scripts/blackbox_logger.py
- Do not modify execution_engine_switch.py
- Do not modify tool_call_action_applier.py
- Do not modify local_action_runner.py
- Do not modify UI
- No repo scan
- Minimal standalone script only

Behavior:
- Input: --task TASK_ID
- Read:
  runtime/execution_engine/<TASK_ID>/ACTION_APPLY_RESULT.json
- Append one JSON line to:
  runtime/blackbox/BLACKBOX_LOG.jsonl
- Create runtime/blackbox directory if missing
- Log fields:
  time
  task
  source
  detected_actions
  applied_actions
  failed_actions
  written_files
  verified_writes
  verification_failed
  failed
  status
- status rules:
  action_applied if applied_actions > 0 and failed_actions == 0
  action_failed if failed_actions > 0
  no_action if detected_actions == 0

Must output exactly this XML:

<write_to_file>
  <path>scripts/blackbox_logger.py</path>
  <content><![CDATA[
from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def read_json(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def decide_status(report: dict) -> str:
    detected = int(report.get("detected_actions") or 0)
    applied = int(report.get("applied_actions") or 0)
    failed = int(report.get("failed_actions") or 0)

    if detected == 0:
        return "no_action"
    if failed > 0:
        return "action_failed"
    if applied > 0:
        return "action_applied"
    return "action_failed"


def build_log_entry(task: str, report: dict) -> dict:
    return {
        "time": now(),
        "task": task,
        "source": report.get("source", ""),
        "detected_actions": int(report.get("detected_actions") or 0),
        "applied_actions": int(report.get("applied_actions") or 0),
        "failed_actions": int(report.get("failed_actions") or 0),
        "written_files": report.get("written_files", []),
        "verified_writes": report.get("verified_writes", []),
        "verification_failed": report.get("verification_failed", []),
        "failed": report.get("failed", []),
        "status": decide_status(report),
    }


def append_blackbox_log(entry: dict) -> Path:
    log_dir = ROOT / "runtime" / "blackbox"
    log_dir.mkdir(parents=True, exist_ok=True)

    log_path = log_dir / "BLACKBOX_LOG.jsonl"

    with log_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    return log_path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", required=True)
    args = parser.parse_args()

    task = args.task
    report_path = ROOT / "runtime" / "execution_engine" / task / "ACTION_APPLY_RESULT.json"

    report = read_json(report_path)
    entry = build_log_entry(task, report)
    log_path = append_blackbox_log(entry)

    print(json.dumps({
        "ok": True,
        "task": task,
        "status": entry["status"],
        "log_path": str(log_path),
        "entry": entry,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
]]></content>
</write_to_file>
