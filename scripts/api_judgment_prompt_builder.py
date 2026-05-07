from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONTEXT_PACK_PATH = ROOT / "runtime" / "api_context" / "API_CONTEXT_PACK.json"
DEFAULT_OUTPUT_PATH = ROOT / "runtime" / "api_context" / "API_JUDGMENT_PROMPT.md"


def resolve_workspace_path(path: str | Path) -> Path:
    value = Path(path)
    return value if value.is_absolute() else ROOT / value


def read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return {"_read_error": str(exc)}
    return data if isinstance(data, dict) else {"value": data}


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def as_json_block(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2)


def build_prompt(context_pack: dict[str, Any]) -> str:
    blueprint = context_pack.get("blueprint_context") if isinstance(context_pack.get("blueprint_context"), dict) else {}
    roadmap = context_pack.get("roadmap_context") if isinstance(context_pack.get("roadmap_context"), dict) else {}
    round_context = context_pack.get("round_context") if isinstance(context_pack.get("round_context"), dict) else {}
    task_context = context_pack.get("task_context") if isinstance(context_pack.get("task_context"), dict) else {}
    result_context = context_pack.get("result_context") if isinstance(context_pack.get("result_context"), dict) else {}
    error_context = context_pack.get("error_context") if isinstance(context_pack.get("error_context"), dict) else {}
    judgment_request = context_pack.get("judgment_request") if isinstance(context_pack.get("judgment_request"), dict) else {}
    output_contract = {
        "decision": "continue|retry|supplement_task|supplement_round|stop",
        "reason": "...",
        "confidence": 0.0,
        "risk_level": "low|medium|high",
        "recommended_next_action": "...",
        "required_files": [],
        "forbidden_actions": [],
    }
    return f"""# API Judgment Prompt

You are a judgment layer for Workbench.

Your role is to decide the next safe control action. Do not chat casually. Do not write code. Do not invent missing evidence.

## Decision Options

Choose exactly one:

- `continue`
- `retry`
- `supplement_task`
- `supplement_round`
- `stop`

## Output Contract

Return only valid JSON. Do not wrap it in Markdown.

```json
{as_json_block(output_contract)}
```

Rules:

- `decision` must be one of `continue`, `retry`, `supplement_task`, `supplement_round`, `stop`.
- `confidence` must be a number from 0.0 to 1.0.
- `risk_level` must be one of `low`, `medium`, `high`.
- `required_files` must be an array of file paths needed for the next action.
- `forbidden_actions` must be an array of actions the executor must not perform.
- If evidence is missing, prefer `stop` or `supplement_task` over guessing.
- If scope drift is true, prefer `stop` unless the context explicitly asks for a fix round.

## Blueprint Layer

```json
{as_json_block(blueprint)}
```

## Roadmap Layer

```json
{as_json_block(roadmap)}
```

## Round Layer

```json
{as_json_block(round_context)}
```

## Task Layer

```json
{as_json_block(task_context)}
```

## Result And Verification Layer

```json
{as_json_block(result_context)}
```

## Error Context

```json
{as_json_block(error_context)}
```

## Judgment Request

```json
{as_json_block(judgment_request)}
```

## Required Judgment

Based only on the context above, decide whether Workbench should continue, retry, supplement the current task, supplement the current round, or stop for human intervention.
"""


def build_api_judgment_prompt(
    context_pack_path: str | Path = DEFAULT_CONTEXT_PACK_PATH,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
) -> dict[str, Any]:
    context_pack_path = resolve_workspace_path(context_pack_path)
    output_path = resolve_workspace_path(output_path)
    context_pack = read_json(context_pack_path)
    prompt = build_prompt(context_pack)
    write_text(output_path, prompt)
    return {
        "status": "prompt_generated",
        "context_pack_path": str(context_pack_path),
        "output_path": str(output_path),
        "round_id": context_pack.get("round_id", ""),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Build an API judgment prompt from API_CONTEXT_PACK.json.")
    parser.add_argument("--context-pack-path", default=str(DEFAULT_CONTEXT_PACK_PATH))
    parser.add_argument("--output-path", default=str(DEFAULT_OUTPUT_PATH))
    args = parser.parse_args()

    result = build_api_judgment_prompt(
        context_pack_path=args.context_pack_path,
        output_path=args.output_path,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
