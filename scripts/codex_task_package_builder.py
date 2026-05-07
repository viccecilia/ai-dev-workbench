from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_QUEUE_ROOT = ROOT / "workbench_execution_queue"
DEFAULT_BLUEPRINT_PATH = ROOT / "runtime" / "project_state" / "PROJECT_BLUEPRINT_STATUS.md"
DEFAULT_PROJECT_BLUEPRINT_PATH = ROOT / "workbench_projects" / "workbench_self" / "runtime" / "project_state" / "PROJECT_BLUEPRINT_STATUS.md"
DEFAULT_OUTPUT_ROOT = ROOT / "runtime" / "codex_tasks"

ROUND_FILES = {
    "round_goal": "ROUND_GOAL.md",
    "task_list": "TASK_LIST.md",
    "allowed_scope": "ALLOWED_SCOPE.md",
    "forbidden_scope": "FORBIDDEN_SCOPE.md",
    "acceptance": "ACCEPTANCE_CRITERIA.md",
    "verification": "VERIFICATION_PLAN.md",
}

OUTPUT_CONTRACT = """# Codex Output Contract

Codex must write execution results into:

```text
runtime/codex_tasks/{round_id}/codex_output/
  RESULT.json
  PATCH_SUMMARY.md
  TEST_OUTPUT.md
  CONCLUSION.md
  ROUND_SUMMARY.md
  TASK_RESULTS/
    {{TASK_ID}}_RESULT.md
```

`RESULT.json` must include:

```json
{{
  "round_id": "{round_id}",
  "declared_completion": true,
  "files_changed": [],
  "commands_run": [],
  "tests_run": [],
  "known_risks": []
}}
```

Rules:

- Do not approve your own completion.
- Do not modify files outside CODEX_ALLOWED_SCOPE.md.
- Do not modify files listed in CODEX_FORBIDDEN_SCOPE.md.
- Use the required markdown headings exactly as written, including capitalization and punctuation.
- Do not rename `## Verification Result` to `## Verification Notes`.
- Do not write only "done" or "completed"; list the concrete files, validation commands, validation result, risks, and next action.

ROUND_SUMMARY.md must include these exact markdown headings and minimum content:

  - `## What Changed`
    - List every task file changed. Use repository-relative paths that also appear in RESULT.json/PATCH_SUMMARY.md.
  - `## Task Status`
    - State the task id and whether Codex declared completion.
  - `## Verification Result`
    - Include the exact validation command(s) from RESULT.json `tests_run` or `commands_run`.
    - Include the validation result using words such as `passed`, `failed`, `success`, or `ok`.
  - `## Incomplete Or Risks`
    - List known risks or write `No known risks.`
  - `## Next Recommendation`
    - State the next action, for example `proceed with Workbench Gate`, `retry`, or `stop`.

TASK_RESULTS/{{TASK_ID}}_RESULT.md must include these exact markdown headings and minimum content:

  - `## What Changed`
    - Describe the concrete task change.
  - `## Modified Files`
    - List every modified/created task file using repository-relative paths.
  - `## Verification Command`
    - Include the exact command(s) used for validation.
  - `## Verification Result`
    - Include the validation outcome using words such as `passed`, `failed`, `success`, or `ok`.
  - `## Risks / Unfinished`
    - List risks/unfinished work or write `No known risks.`
  - `## Next Recommendation`
    - State the next action.
- If a required test cannot be run, record that explicitly in TEST_OUTPUT.md and CONCLUSION.md.
- Workbench Gate decides accepted / failed after collecting these artifacts.
"""


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def resolve_workspace_path(path: str | Path) -> Path:
    value = Path(path)
    return value if value.is_absolute() else ROOT / value


def read_text(path: str | Path, default: str = "") -> str:
    target = resolve_workspace_path(path)
    if not target.exists():
        return default
    return target.read_text(encoding="utf-8", errors="replace")


def write_text(path: str | Path, text: str) -> None:
    target = resolve_workspace_path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


def default_blueprint_path() -> Path:
    if DEFAULT_PROJECT_BLUEPRINT_PATH.exists():
        return DEFAULT_PROJECT_BLUEPRINT_PATH
    return DEFAULT_BLUEPRINT_PATH


def load_round_inputs(round_dir: str | Path, blueprint_path: str | Path | None = None) -> dict[str, str]:
    source = resolve_workspace_path(round_dir)
    blueprint = resolve_workspace_path(blueprint_path) if blueprint_path else default_blueprint_path()
    inputs = {
        "blueprint": read_text(blueprint, default="# Project Blueprint Status\n\nNo blueprint status found yet."),
        "blueprint_path": str(blueprint),
        "round_dir": str(source),
    }
    for key, filename in ROUND_FILES.items():
        inputs[key] = read_text(source / filename, default=f"# Missing {filename}\n")
    return inputs


def build_codex_task_brief(round_id: str, inputs: dict[str, str]) -> str:
    return f"""# Codex Task Brief

Generated At: `{now()}`

Round ID: `{round_id}`

## Project Blueprint Context

{inputs["blueprint"]}

## Round Goal

{inputs["round_goal"]}

## Task List

{inputs["task_list"]}

## Allowed Scope

See `CODEX_ALLOWED_SCOPE.md`.

## Forbidden Scope

See `CODEX_FORBIDDEN_SCOPE.md`.

## Acceptance Criteria

See `CODEX_ACCEPTANCE.md`.

## Output Contract

See `CODEX_OUTPUT_CONTRACT.md`.

## Required Output Quality Rules

- Read `CODEX_OUTPUT_CONTRACT.md` before writing any output artifact.
- Use every required markdown heading exactly as written.
- Do not replace `## Verification Result` with `## Verification Notes`.
- Do not write a generic completion summary. Include changed file paths, verification command(s), verification result, risks/unfinished work, and next recommendation.
- Make `ROUND_SUMMARY.md`, `PATCH_SUMMARY.md`, `RESULT.json.files_changed`, and `TASK_RESULTS/{{TASK_ID}}_RESULT.md` consistent with the same task file paths.

## Execution Rule

Read this task package as the source of truth. Do not rely on chat context for hidden requirements.
"""


def build_codex_output_contract(round_id: str) -> str:
    return OUTPUT_CONTRACT.format(round_id=round_id)


def build_codex_task_package(
    round_id: str,
    round_dir: str | Path | None = None,
    blueprint_path: str | Path | None = None,
    output_root: str | Path = DEFAULT_OUTPUT_ROOT,
) -> dict[str, Any]:
    source_round_dir = resolve_workspace_path(round_dir) if round_dir else DEFAULT_QUEUE_ROOT / round_id
    target_dir = resolve_workspace_path(output_root) / round_id
    inputs = load_round_inputs(source_round_dir, blueprint_path=blueprint_path)

    outputs = {
        "CODEX_TASK_BRIEF.md": build_codex_task_brief(round_id, inputs),
        "CODEX_ALLOWED_SCOPE.md": inputs["allowed_scope"],
        "CODEX_FORBIDDEN_SCOPE.md": inputs["forbidden_scope"],
        "CODEX_ACCEPTANCE.md": inputs["acceptance"],
        "CODEX_OUTPUT_CONTRACT.md": build_codex_output_contract(round_id),
    }
    for filename, text in outputs.items():
        write_text(target_dir / filename, text)

    manifest = {
        "round_id": round_id,
        "status": "codex_task_package_generated",
        "round_dir": str(source_round_dir),
        "blueprint_path": inputs["blueprint_path"],
        "output_dir": str(target_dir),
        "files": sorted(outputs.keys()),
        "generated_at": now(),
    }
    write_text(target_dir / "CODEX_TASK_PACKAGE_MANIFEST.json", json.dumps(manifest, ensure_ascii=False, indent=2))
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a standard Codex task package from a Workbench round package.")
    parser.add_argument("--round-id", required=True)
    parser.add_argument("--round-dir", default="")
    parser.add_argument("--blueprint-path", default="")
    parser.add_argument("--output-root", default=str(DEFAULT_OUTPUT_ROOT))
    args = parser.parse_args()

    result = build_codex_task_package(
        round_id=args.round_id,
        round_dir=args.round_dir or None,
        blueprint_path=args.blueprint_path or None,
        output_root=args.output_root,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
