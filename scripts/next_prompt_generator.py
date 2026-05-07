# scripts/next_prompt_generator.py
from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional, List

ROOT = Path(__file__).resolve().parents[1]
ENGINE_CONFIG_PATH = ROOT / "config" / "execution_engine_config.json"

def now() -> str:
    return datetime.now().isoformat(timespec="seconds")

def read_json(path: Path) -> Optional[Dict[str, Any]]:
    if not path.exists():
        return None
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as exc:
        return {"_read_error": str(exc), "_path": str(path)}

def read_text(path: Path) -> str:
    if not path.exists():
        return ""
    try:
        return path.read_text(encoding="utf-8")
    except Exception as exc:
        return f"[READ_ERROR] {path}: {exc}"

def write_json(path: Path, data: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")

def load_engine_config() -> Dict[str, Any]:
    data = read_json(ENGINE_CONFIG_PATH)
    if not data:
        raise FileNotFoundError(f"execution engine config not found: {ENGINE_CONFIG_PATH}")
    return data

def choose_engine(config: Dict[str, Any], requested_engine: Optional[str] = None) -> str:
    engines = config.get("engines", {})
    if requested_engine:
        if requested_engine not in engines:
            raise KeyError(f"Unknown engine: {requested_engine}")
        return requested_engine
    active = config.get("active_engine")
    if active in engines and engines[active].get("enabled", False):
        return active
    cost_mode = config.get("cost_mode", "cheapest")
    for key in config.get("engine_selection_rules", {}).get(cost_mode, []):
        if key in engines and engines[key].get("enabled", False):
            return key
    return "manual_chatgpt_plus"

def collect_context(prev_task: str) -> Dict[str, Any]:
    result_dir = ROOT / "runtime" / "results" / prev_task
    review_dir = ROOT / "runtime" / "codex_result_review" / prev_task
    visual_dir = ROOT / "runtime" / "visual_review" / prev_task
    retry_dir = ROOT / "runtime" / "retry" / prev_task
    return {
        "prev_task": prev_task,
        "result_json": read_json(result_dir / "result.json"),
        "verification_json": read_json(result_dir / "verification.json"),
        "logs_txt": read_text(result_dir / "logs.txt"),
        "review_json": read_json(review_dir / "codex_result_review.json"),
        "review_md": read_text(review_dir / "CODEX_RESULT_REVIEW.md"),
        "visual_review_md": read_text(visual_dir / "VISUAL_REVIEW.md"),
        "retry_plan_json": read_json(retry_dir / "retry_plan.json"),
        "paths": {
            "result_dir": str(result_dir),
            "review_dir": str(review_dir),
            "visual_dir": str(visual_dir),
            "retry_dir": str(retry_dir),
        },
    }

def infer_status(ctx: Dict[str, Any]) -> Dict[str, Any]:
    review = ctx.get("review_json") or {}
    result = ctx.get("result_json") or {}
    verification = ctx.get("verification_json") or {}
    visual = ctx.get("visual_review_md") or ""
    status = review.get("status") or result.get("status") or "unknown"
    recommendation = review.get("recommendation") or result.get("next_recommendation") or "manual_review"
    confidence = review.get("confidence")
    blob = json.dumps({"review": review, "result": result, "verification": verification, "visual": visual[:2000]}, ensure_ascii=False).lower()
    warnings: List[str] = []
    if "warning" in blob:
        warnings.append("review_warning")
    if "blank" in blob or "empty" in blob:
        warnings.append("possible_blank_page")
    if "backend_files_touched" in blob and "true" in blob:
        warnings.append("backend_touch_risk")
    if "login" in blob and ("failed" in blob or "error" in blob):
        warnings.append("login_or_route_risk")
    if "visual" in blob and ("failed" in blob or "not visible" in blob):
        warnings.append("visual_review_risk")
    return {"status": status, "recommendation": recommendation, "confidence": confidence, "warning_signals": warnings}

def build_prompt(prev_task: str, next_task: str, goal: str, engine: str, config: Dict[str, Any], ctx: Dict[str, Any], inferred: Dict[str, Any], target_project: str, scan_scope: str, output_scope: str) -> str:
    engine_info = config.get("engines", {}).get(engine, {})
    warning_lines = "\n".join(f"- {x}" for x in inferred.get("warning_signals", [])) or "- none"
    return f"""# NEXT EXECUTION PROMPT

## Recommended Engine

`{engine}`

Engine type: `{engine_info.get('type', 'unknown')}`  
Autonomy: `{config.get('autonomy', 'prompt_only')}`  
Cost mode: `{config.get('cost_mode', 'cheapest')}`

## Project Path

```text
{target_project}
```

## Previous Task

```text
{prev_task}
```

Previous status:

```text
status={inferred.get('status')}
recommendation={inferred.get('recommendation')}
confidence={inferred.get('confidence')}
```

Warning signals:

{warning_lines}

## Current Task

```text
{next_task}
```

## Goal

{goal}

## Strict Boundary

Allowed scan scope:

```text
{scan_scope}
```

Do NOT scan full repository.

Do NOT touch:

```text
backend logic
database schema
API routes
parser logic
order lifecycle
dispatch logic
auth/login logic
upload backend
location backend
finance logic
```

Only modify files directly required by this task.

## Required Output

Write outputs to:

```text
{output_scope}
```

Required files:

```text
result.json
verification.json
logs.txt
patch.diff
```

`result.json` must include:

```json
{{
  "task_id": "{next_task}",
  "status": "completed",
  "files_changed": [],
  "summary": "",
  "ui_only_confirmed": true,
  "backend_files_touched": false,
  "manual_check_needed": true,
  "next_recommendation": ""
}}
```

## Context From Previous Task

Workbench result dir:

```text
{ctx['paths']['result_dir']}
```

Workbench review dir:

```text
{ctx['paths']['review_dir']}
```

Workbench visual dir:

```text
{ctx['paths']['visual_dir']}
```

## Execution Rule

Do not explain only. Actually write the required files.

If blocked, still write `result.json` with a clear blocker.
"""

def run(prev_task: str, next_task: str, goal: str, engine: Optional[str] = None, target_project: str = r"C:\PycharmProjects\pythonProject - 1\planfome", scan_scope: str = "portal_driver/\ndriver_app/\nui/", output_scope: Optional[str] = None) -> Dict[str, Any]:
    config = load_engine_config()
    selected_engine = choose_engine(config, engine)
    ctx = collect_context(prev_task)
    inferred = infer_status(ctx)
    output_scope = output_scope or f"runtime/results/{next_task}/"
    prompt = build_prompt(prev_task, next_task, goal, selected_engine, config, ctx, inferred, target_project, scan_scope, output_scope)
    out_dir = ROOT / "runtime" / "next_prompt" / next_task
    data = {
        "schema_version": "r003_1a",
        "created_at": now(),
        "prev_task": prev_task,
        "next_task": next_task,
        "goal": goal,
        "recommended_engine": selected_engine,
        "engine_type": config.get("engines", {}).get(selected_engine, {}).get("type"),
        "autonomy": config.get("autonomy"),
        "cost_mode": config.get("cost_mode"),
        "inferred_previous_status": inferred,
        "target_project": target_project,
        "scan_scope": scan_scope,
        "output_scope": output_scope,
        "prompt_path": str(out_dir / "NEXT_PROMPT.md"),
    }
    write_json(out_dir / "NEXT_TASK.json", data)
    write_text(out_dir / "NEXT_PROMPT.md", prompt)
    return data

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--prev-task", required=True)
    parser.add_argument("--next-task", required=True)
    parser.add_argument("--goal", required=True)
    parser.add_argument("--engine", default=None)
    parser.add_argument("--target-project", default=r"C:\PycharmProjects\pythonProject - 1\planfome")
    parser.add_argument("--scan-scope", default="portal_driver/\ndriver_app/\nui/")
    parser.add_argument("--output-scope", default=None)
    args = parser.parse_args()
    result = run(args.prev_task, args.next_task, args.goal, args.engine, args.target_project, args.scan_scope, args.output_scope)
    print("========== NEXT PROMPT GENERATED ==========")
    print(f"[PREV_TASK] {result['prev_task']}")
    print(f"[NEXT_TASK] {result['next_task']}")
    print(f"[ENGINE] {result['recommended_engine']}")
    print(f"[AUTONOMY] {result['autonomy']}")
    print(f"[OUTPUT] {result['prompt_path']}")

if __name__ == "__main__":
    main()
