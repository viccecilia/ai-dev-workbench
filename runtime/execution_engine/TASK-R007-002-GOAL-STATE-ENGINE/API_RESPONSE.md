Need inspect relevant files only.
I’m unable to modify files directly in this environment because no file-access/tool interface is available. Please add the following file as `scripts/goal_state_engine.py`.

```python
#!/usr/bin/env python3
"""
Goal State Engine

Reads current governance/project state from local files and emits:

1. GOAL_STATE.json
2. POSITION_REPORT.md
3. EXECUTION_BOUNDARY.md

This script is intentionally local and conservative:
- It does not modify queue, execution, context brain, database, or UI.
- It does not require a new architecture.
- It reads only expected governance/artifact files when present.
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


ROOT = Path(__file__).resolve().parents[1]

OUTPUT_GOAL_STATE = ROOT / "GOAL_STATE.json"
OUTPUT_POSITION_REPORT = ROOT / "POSITION_REPORT.md"
OUTPUT_EXECUTION_BOUNDARY = ROOT / "EXECUTION_BOUNDARY.md"

KNOWN_INPUTS = {
    "blueprint": [
        ROOT / "CURRENT_BLUEPRINT.md",
        ROOT / "BLUEPRINT.md",
        ROOT / "docs" / "CURRENT_BLUEPRINT.md",
    ],
    "round": [
        ROOT / "CURRENT_ROUND.md",
        ROOT / "ROUND.md",
        ROOT / "ROUND_STATE.json",
        ROOT / "round_state.json",
    ],
    "task": [
        ROOT / "CURRENT_TASK.md",
        ROOT / "TASK.md",
        ROOT / "TASK_STATE.json",
        ROOT / "task_state.json",
    ],
    "feedback": [
        ROOT / "FEEDBACK.md",
        ROOT / "feedback.md",
        ROOT / "REVIEW_FEEDBACK.md",
        ROOT / "ARTIFACTS" / "FEEDBACK.md",
    ],
    "validation": [
        ROOT / "VALIDATION.md",
        ROOT / "validation.md",
        ROOT / "VALIDATION_RESULT.json",
        ROOT / "validation_result.json",
        ROOT / "ARTIFACTS" / "VALIDATION.md",
    ],
    "retry": [
        ROOT / "retry_plan.json",
        ROOT / "RETRY_PLAN.md",
    ],
}


COMPLETION_PATTERNS = [
    r"\bcomplete\b",
    r"\bcompleted\b",
    r"\bdone\b",
    r"\bpass(?:ed|es)?\b",
    r"\bsuccess(?:ful|fully)?\b",
    r"\bvalidated\b",
    r"\bapproved\b",
    r"\bmerged\b",
]

INCOMPLETE_PATTERNS = [
    r"\bincomplete\b",
    r"\bnot complete\b",
    r"\bnot completed\b",
    r"\bfail(?:ed|ure|ing)?\b",
    r"\berror\b",
    r"\bblocked\b",
    r"\bretry\b",
    r"\bmissing\b",
    r"\brejected\b",
    r"\bneeds?\b",
    r"\btodo\b",
]

PREMATURE_DONE_PATTERNS = [
    r"\bphase complete\b",
    r"\bproject complete\b",
    r"\ball tasks complete\b",
    r"\bfully complete\b",
    r"\bfinished\b",
    r"\bship(?:ped)?\b",
]

OVER_EXECUTION_PATTERNS = [
    r"\barchitecture rewrite\b",
    r"\brewrite\b",
    r"\brefactor\b",
    r"\bnew execution engine\b",
    r"\bmodify queue engine\b",
    r"\bmodify execution engine\b",
    r"\bmodify context brain\b",
    r"\bui redesign\b",
    r"\bdatabase migration\b",
    r"\bproduct expansion\b",
]


def read_text(path: Path) -> Optional[str]:
    try:
        if path.exists() and path.is_file():
            return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    return None


def read_json(path: Path) -> Optional[Dict[str, Any]]:
    text = read_text(path)
    if not text:
        return None
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, dict) else {"value": data}


def first_existing(paths: List[Path]) -> Tuple[Optional[Path], Optional[str], Optional[Dict[str, Any]]]:
    for path in paths:
        text = read_text(path)
        if text is None:
            continue
        parsed = None
        if path.suffix.lower() == ".json":
            parsed = read_json(path)
        return path, text, parsed
    return None, None, None


def find_all_existing(paths: List[Path]) -> List[Dict[str, Any]]:
    found: List[Dict[str, Any]] = []
    for path in paths:
        text = read_text(path)
        if text is None:
            continue
        parsed = read_json(path) if path.suffix.lower() == ".json" else None
        found.append(
            {
                "path": str(path.relative_to(ROOT)),
                "text": text,
                "json": parsed,
            }
        )
    return found


def contains_any(text: str, patterns: List[str]) -> bool:
    lowered = text.lower()
    return any(re.search(pattern, lowered, flags=re.IGNORECASE) for pattern in patterns)


def extract_field(data: Optional[Dict[str, Any]], keys: List[str]) -> Optional[Any]:
    if not data:
        return None

    queue = [data]
    seen = set()

    while queue:
        current = queue.pop(0)
        ident = id(current)
        if ident in seen:
            continue
        seen.add(ident)

        if isinstance(current, dict):
            for key, value in current.items():
                if key.lower() in keys:
                    return value
                if isinstance(value, (dict, list)):
                    queue.append(value)
        elif isinstance(current, list):
            for value in current:
                if isinstance(value, (dict, list)):
                    queue.append(value)

    return None


def extract_task_id(texts: List[str], json_docs: List[Optional[Dict[str, Any]]]) -> Optional[str]:
    for data in json_docs:
        value = extract_field(data, ["task", "task_id", "current_task", "id"])
        if isinstance(value, str) and value.strip():
            return value.strip()

    for text in texts:
        match = re.search(r"\bTASK-[A-Z0-9-]+", text)
        if match:
            return match.group(0)

    return None


def extract_phase(texts: List[str], json_docs: List[Optional[Dict[str, Any]]]) -> Optional[str]:
    for data in json_docs:
        value = extract_field(data, ["phase", "current_phase"])
        if isinstance(value, str) and value.strip():
            return value.strip()

    for text in texts:
        match = re.search(r"Current Phase\s*:?\s*(.+)", text, flags=re.IGNORECASE)
        if match:
            return match.group(1).strip()

        match = re.search(r"\bR\d{3}\b[^\n]*", text)
        if match:
            return match.group(0).strip()

    return None


def extract_round(texts: List[str], json_docs: List[Optional[Dict[str, Any]]]) -> Optional[str]:
    for data in json_docs:
        value = extract_field(data, ["round", "current_round"])
        if isinstance(value, str) and value.strip():
            return value.strip()

    for text in texts:
        match = re.search(r"Current Round\s*:?\s*(.+)", text, flags=re.IGNORECASE)
        if match:
            return match.group(1).strip()

        match = re.search(r"\bR\d{3}\b[^\n]*", text)
        if match:
            return match.group(0).strip()

    return None


def status_from_json(data: Optional[Dict[str, Any]]) -> Optional[str]:
    value = extract_field(data, ["status", "state", "result", "validation_status", "outcome"])
    if value is None:
        return None
    if isinstance(value, bool):
        return "complete" if value else "incomplete"
    if isinstance(value, str):
        return value.strip().lower()
    return str(value).strip().lower()


def determine_task_completion(
    task_text: str,
    feedback_text: str,
    validation_text: str,
    task_json: Optional[Dict[str, Any]],
    validation_json: Optional[Dict[str, Any]],
) -> Tuple[bool, str, List[str]]:
    evidence: List[str] = []

    task_status = status_from_json(task_json)
    validation_status = status_from_json(validation_json)

    incomplete_source = "\n".join([feedback_text, validation_text])
    complete_source = "\n".join([task_text, validation_text])

    if task_status:
        evidence.append(f"task status: {task_status}")
    if validation_status:
        evidence.append(f"validation status: {validation_status}")

    if task_status and contains_any(task_status, INCOMPLETE_PATTERNS):
        return False, "task status indicates incomplete", evidence

    if validation_status and contains_any(validation_status, INCOMPLETE_PATTERNS):
        return False, "validation status indicates incomplete", evidence

    if contains_any(incomplete_source, INCOMPLETE_PATTERNS):
        evidence.append("feedback/validation contains incomplete signal")
        return False, "feedback or validation indicates remaining work", evidence

    if task_status and contains_any(task_status, COMPLETION_PATTERNS):
        return True, "task status indicates complete", evidence

    if validation_status and contains_any(validation_status, COMPLETION_PATTERNS):
        return True, "validation status indicates complete", evidence

    if contains_any(complete_source, COMPLETION_PATTERNS):
        evidence.append("task/validation contains completion signal")
        return True, "task or validation contains completion signal", evidence

    return False, "no reliable completion evidence found", evidence


def determine_phase_completion(
    blueprint_text: str,
    round_text: str,
    task_complete: bool,
    feedback_text: str,
    validation_text: str,
) -> Tuple[bool, str, List[str]]:
    evidence: List[str] = []

    combined = "\n".join([blueprint_text, round_text, feedback_text, validation_text])

    if contains_any(combined, INCOMPLETE_PATTERNS):
        evidence.append("phase inputs contain incomplete signal")
        return False, "phase still has incomplete/retry/blocking signals", evidence

    if not task_complete:
        evidence.append("current task is not complete")
        return False, "current task incomplete", evidence

    explicit_phase_done = re.search(
        r"\bphase\b.{0,40}\b(complete|completed|done|approved|validated)\b",
        combined,
        flags=re.IGNORECASE | re.DOTALL,
    )
    if explicit_phase_done:
        evidence.append("explicit phase completion signal found")
        return True, "explicit phase completion signal found", evidence

    return False, "no explicit phase completion evidence found", evidence


def detect_premature_completion(
    phase_complete: bool,
    task_complete: bool,
    all_text: str,
) -> Tuple[bool, str]:
    if phase_complete:
        return False, "phase completion is supported"

    if contains_any(all_text, PREMATURE_DONE_PATTERNS):
        return True, "completion language found without sufficient phase completion evidence"

    if task_complete and re.search(r"\bphase\b.{0,40}\bcomplete\b", all_text, flags=re.IGNORECASE | re.DOTALL):
        return True, "phase completion claimed from task-level completion only"

    return False, "no premature completion claim detected"


def detect_over_execution(all_text: str) -> Tuple[bool, List[str]]:
    hits: List[str] = []
    lowered = all_text.lower()

    for pattern in OVER_EXECUTION_PATTERNS:
        if re.search(pattern, lowered, flags=re.IGNORECASE):
            hits.append(pattern.replace(r"\b", "").replace("\\", ""))

    forbidden_claims = [
        "modify queue engine",
        "modify execution engine",
        "modify context brain",
        "ui redesign",
        "database migration",
        "architecture rewrite",
        "new execution engine",
    ]

    for claim in forbidden_claims:
        if claim in lowered and claim not in hits:
            hits.append(claim)

    return bool(hits), sorted(set(hits))


def determine_next_actions(
    task_complete: bool,
    phase_complete: bool,
    premature_completion: bool,
    over_execution: bool,
) -> List[str]:
    if over_execution:
        return [
            "Stop expansion immediately.",
            "Revert or isolate out-of-bound changes before continuing.",
            "Return to the active task boundary.",
        ]

    if premature_completion:
        return [
            "Do not announce phase/project completion.",
            "Validate current task evidence.",
            "Continue only with the next allowed governance step.",
        ]

    if not task_complete:
        return [
            "Continue the current task only.",
            "Patch only files required by the active task.",
            "Run or record validation evidence.",
        ]

    if task_complete and not phase_complete:
        return [
            "Record task completion evidence.",
            "Move to the next queued/allowed task if available.",
            "Do not declare phase completion without explicit phase evidence.",
        ]

    return [
        "Record phase completion evidence.",
        "Prepare next round/phase boundary if explicitly requested.",
        "Do not expand scope beyond governance handoff.",
    ]


def summarize_inputs(inputs: Dict[str, List[Dict[str, Any]]]) -> Dict[str, List[str]]:
    return {
        key: [item["path"] for item in value]
        for key, value in inputs.items()
    }


def generate_markdown_report(goal_state: Dict[str, Any]) -> str:
    lines = [
        "# Position Report",
        "",
        f"Generated At: {goal_state['generated_at']}",
        "",
        "## Current Position",
        "",
        f"- Phase: {goal_state.get('phase') or 'Unknown'}",
        f"- Round: {goal_state.get('round') or 'Unknown'}",
        f"- Task: {goal_state.get('task') or 'Unknown'}",
        "",
        "## Completion Assessment",
        "",
        f"- Current task complete: `{goal_state['task_complete']}`",
        f"- Current phase complete: `{goal_state['phase_complete']}`",
        f"- Premature completion risk: `{goal_state['premature_completion']}`",
        f"- Over-execution risk: `{goal_state['over_execution']}`",
        "",
        "## Reasoning",
        "",
        f"- Task completion reason: {goal_state['reasons']['task_completion']}",
        f"- Phase completion reason: {goal_state['reasons']['phase_completion']}",
        f"- Premature completion reason: {goal_state['reasons']['premature_completion']}",
        "",
        "## Evidence",
        "",
    ]

    task_evidence = goal_state["evidence"].get("task", [])
    phase_evidence = goal_state["evidence"].get("phase", [])

    lines.append("### Task Evidence")
    if task_evidence:
        lines.extend([f"- {item}" for item in task_evidence])
    else:
        lines.append("- No explicit task evidence found.")

    lines.append("")
    lines.append("### Phase Evidence")
    if phase_evidence:
        lines.extend([f"- {item}" for item in phase_evidence])
    else:
        lines.append("- No explicit phase evidence found.")

    lines.extend(
        [
            "",
            "## Input Files",
            "",
        ]
    )

    for category, paths in goal_state["inputs"].items():
        lines.append(f"### {category}")
        if paths:
            lines.extend([f"- `{path}`" for path in paths])
        else:
            lines.append("- Not found")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def generate_boundary_doc(goal_state: Dict[str, Any]) -> str:
    lines = [
        "# Execution Boundary",
        "",
        f"Generated At: {goal_state['generated_at']}",
        "",
        "## Allowed Next Actions",
        "",
    ]

    lines.extend([f"- {action}" for action in goal_state["next_allowed_actions"]])

    lines.extend(
        [
            "",
            "## Current Boundary",
            "",
            "- Do not rewrite unrelated modules.",
            "- Do not change queue, execution engine, context brain, database, or UI unless explicitly requested.",
            "- Keep changes local to the active governance/task scope.",
            "- Do not announce phase/project completion unless supported by explicit evidence.",
            "- Do not expand product scope.",
            "",
            "## Current State Flags",
            "",
            f"- Task complete: `{goal_state['task_complete']}`",
            f"- Phase complete: `{goal_state['phase_complete']}`",
            f"- Premature completion: `{goal_state['premature_completion']}`",
            f"- Over-execution: `{goal_state['over_execution']}`",
        ]
    )

    if goal_state.get("over_execution_hits"):
        lines.extend(
            [
                "",
                "## Over-Execution Signals",
                "",
            ]
        )
        lines.extend([f"- {hit}" for hit in goal_state["over_execution_hits"]])

    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    inputs = {
        category: find_all_existing(paths)
        for category, paths in KNOWN_INPUTS.items()
    }

    selected = {}
    for category, paths in KNOWN_INPUTS.items():
        path, text, parsed = first_existing(paths)
        selected[category] = {
            "path": path,
            "text": text or "",
            "json": parsed,
        }

    all_text = "\n\n".join(
        item["text"]
        for group in inputs.values()
        for item in group
        if item.get("text")
    )

    json_docs = [selected[key]["json"] for key in selected]

    phase = extract_phase(
        [selected["blueprint"]["text"], selected["round"]["text"]],
        json_docs,
    )
    round_name = extract_round(
        [selected["round"]["text"], selected["blueprint"]["text"]],
        json_docs,
    )
    task_id = extract_task_id(
        [selected["task"]["text"], selected["blueprint"]["text"], selected["round"]["text"]],
        json_docs,
    )

    task_complete, task_reason, task_evidence = determine_task_completion(
        task_text=selected["task"]["text"],
        feedback_text=selected["feedback"]["text"],
        validation_text=selected["validation"]["text"],
        task_json=selected["task"]["json"],
        validation_json=selected["validation"]["json"],
    )

    phase_complete, phase_reason, phase_evidence = determine_phase_completion(
        blueprint_text=selected["blueprint"]["text"],
        round_text=selected["round"]["text"],
        task_complete=task_complete,
        feedback_text=selected["feedback"]["text"],
        validation_text=selected["validation"]["text"],
    )

    premature_completion, premature_reason = detect_premature_completion(
        phase_complete=phase_complete,
        task_complete=task_complete,
        all_text=all_text,
    )

    over_execution, over_execution_hits = detect_over_execution(all_text)

    next_actions = determine_next_actions(
        task_complete=task_complete,
        phase_complete=phase_complete,
        premature_completion=premature_completion,
        over_execution=over_execution,
    )

    goal_state: Dict[str, Any] = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "phase": phase,
        "round": round_name,
        "task": task_id,
        "task_complete": task_complete,
        "phase_complete": phase_complete,
        "premature_completion": premature_completion,
        "over_execution": over_execution,
        "over_execution_hits": over_execution_hits,
        "next_allowed_actions": next_actions,
        "reasons": {
            "task_completion": task_reason,
            "phase_completion": phase_reason,
            "premature_completion": premature_reason,
        },
        "evidence": {
            "task": task_evidence,
            "phase": phase_evidence,
        },
        "inputs": summarize_inputs(inputs),
    }

    OUTPUT_GOAL_STATE.write_text(
        json.dumps(goal_state, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    OUTPUT_POSITION_REPORT.write_text(
        generate_markdown_report(goal_state),
        encoding="utf-8",
    )
    OUTPUT_EXECUTION_BOUNDARY.write_text(
        generate_boundary_doc(goal_state),
        encoding="utf-8",
    )

    print(f"Wrote {OUTPUT_GOAL_STATE.relative_to(ROOT)}")
    print(f"Wrote {OUTPUT_POSITION_REPORT.relative_to(ROOT)}")
    print(f"Wrote {OUTPUT_EXECUTION_BOUNDARY.relative_to(ROOT)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```