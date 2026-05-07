from __future__ import annotations

import argparse
import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CODEX_TASK_ROOT = ROOT / "runtime" / "codex_tasks"
DEFAULT_RESULTS_ROOT = ROOT / "runtime" / "results"

REQUIRED_ARTIFACTS = [
    "RESULT.json",
    "PATCH_SUMMARY.md",
    "TEST_OUTPUT.md",
    "CONCLUSION.md",
    "ROUND_SUMMARY.md",
]


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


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


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def codex_output_dir(round_id: str, codex_task_root: str | Path = DEFAULT_CODEX_TASK_ROOT) -> Path:
    return resolve_workspace_path(codex_task_root) / round_id / "codex_output"


def result_archive_dir(round_id: str, results_root: str | Path = DEFAULT_RESULTS_ROOT) -> Path:
    return resolve_workspace_path(results_root) / round_id


def artifact_paths(source_dir: Path) -> dict[str, Path]:
    return {name: source_dir / name for name in REQUIRED_ARTIFACTS}


def missing_artifacts(source_dir: Path) -> list[str]:
    missing = [name for name, path in artifact_paths(source_dir).items() if not path.exists()]
    task_results_dir = source_dir / "TASK_RESULTS"
    if not task_results_dir.exists() or not any(task_results_dir.glob("*_RESULT.md")):
        missing.append("TASK_RESULTS/*_RESULT.md")
    return missing


def build_blocked_result(round_id: str, source_dir: Path, target_dir: Path, missing: list[str]) -> dict[str, Any]:
    risks = [f"{name} is missing from Codex output." for name in missing]
    return {
        "round_id": round_id,
        "status": "blocked",
        "declared_completion": False,
        "files_changed": [],
        "commands_run": [],
        "tests_run": [],
        "known_risks": risks,
        "source_artifacts": {
            "codex_output_dir": str(source_dir),
        },
        "intake_status": "blocked",
        "intake_missing_artifacts": missing,
        "intaked_at": now(),
    }


def normalize_result(round_id: str, source_result: dict[str, Any], source_dir: Path) -> dict[str, Any]:
    result = dict(source_result)
    result["round_id"] = str(result.get("round_id") or round_id)
    if not result.get("task_id"):
        result["task_id"] = infer_task_id_from_task_results(source_dir) or round_id
    result.setdefault("status", "collected")
    result.setdefault("declared_completion", False)
    result.setdefault("files_changed", [])
    result.setdefault("commands_run", [])
    result.setdefault("tests_run", [])
    result.setdefault("known_risks", [])
    source_artifacts = result.get("source_artifacts") if isinstance(result.get("source_artifacts"), dict) else {}
    source_artifacts.update({name: str(source_dir / name) for name in REQUIRED_ARTIFACTS if (source_dir / name).exists()})
    result["source_artifacts"] = source_artifacts
    result["intake_status"] = "collected"
    result["intaked_at"] = now()
    return result


def infer_task_id_from_task_results(source_dir: Path) -> str:
    task_results_dir = source_dir / "TASK_RESULTS"
    if not task_results_dir.exists():
        return ""
    candidates = sorted(task_results_dir.glob("*_RESULT.md"))
    for path in candidates:
        stem = path.name.removesuffix("_RESULT.md")
        if stem.startswith("TASK-"):
            return stem
    if candidates:
        return candidates[0].name.removesuffix("_RESULT.md")
    return ""


def copy_optional_task_results(source_dir: Path, target_dir: Path) -> list[str]:
    source_task_results = source_dir / "TASK_RESULTS"
    if not source_task_results.exists():
        return []
    copied: list[str] = []
    for source in sorted(source_task_results.glob("*.md")):
        target = target_dir / "TASK_RESULTS" / source.name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        copied.append(str(target))
    return copied


def remove_stale_round_task_result(round_id: str, task_id: str, source_dir: Path, target_dir: Path) -> str:
    if not task_id or task_id == round_id:
        return ""
    stale_source = source_dir / "TASK_RESULTS" / f"{round_id}_RESULT.md"
    stale_target = target_dir / "TASK_RESULTS" / f"{round_id}_RESULT.md"
    if stale_source.exists() or not stale_target.exists():
        return ""
    stale_target.unlink()
    return str(stale_target)


def build_task_result(round_id: str, result: dict[str, Any], target_dir: Path) -> str:
    task_id = str(result.get("task_id") or round_id)
    files = result.get("files_changed") if isinstance(result.get("files_changed"), list) else []
    tests = result.get("tests_run") if isinstance(result.get("tests_run"), list) else []
    risks = result.get("known_risks") if isinstance(result.get("known_risks"), list) else []
    files_text = "\n".join(f"- {item}" for item in files) if files else "- No changed files recorded."
    tests_text = "\n".join(f"- {item}" for item in tests) if tests else "- No tests recorded."
    risks_text = "\n".join(f"- {item}" for item in risks) if risks else "- No known risks recorded."
    return f"""# Codex Task Result

Round: `{round_id}`

Task: `{task_id}`

Status: `{result.get("status")}`

Declared Completion: `{result.get("declared_completion")}`

Archive: `{target_dir}`

## What Changed
- Codex task `{task_id}` produced status `{result.get("status")}` with declared completion `{result.get("declared_completion")}`.

## Modified Files

{files_text}

## Verification Command

{tests_text}

## Verification Result

- Intake status: `{result.get("intake_status")}`

## Risks / Unfinished

{risks_text}

## Next Recommendation

- Continue only if Workbench verification and Gate pass.
"""


def intake_codex_result(
    round_id: str,
    codex_task_root: str | Path = DEFAULT_CODEX_TASK_ROOT,
    results_root: str | Path = DEFAULT_RESULTS_ROOT,
) -> dict[str, Any]:
    source_dir = codex_output_dir(round_id, codex_task_root=codex_task_root)
    target_dir = result_archive_dir(round_id, results_root=results_root)
    missing = missing_artifacts(source_dir)
    copied: list[str] = []

    if missing:
        result = build_blocked_result(round_id, source_dir, target_dir, missing)
        write_json(target_dir / "RESULT.json", result)
        missing_text = ", ".join(missing)
        write_text(target_dir / "PATCH_SUMMARY.md", f"# Patch Summary\n\nCodex output intake is blocked because required artifacts are missing: {missing_text}.\n")
        write_text(target_dir / "TEST_OUTPUT.md", f"# Test Output\n\nCodex output intake is blocked because required artifacts are missing: {missing_text}.\n")
        write_text(target_dir / "CONCLUSION.md", f"# Conclusion\n\nCodex output intake is blocked because required artifacts are missing: {missing_text}.\n")
        write_text(target_dir / "ROUND_SUMMARY.md", f"# Round Summary\n\nCodex output intake is blocked because required artifacts are missing: {missing_text}.\n")
        write_text(target_dir / "TASK_RESULTS" / f"{round_id}_RESULT.md", build_task_result(round_id, result, target_dir))
        status = "blocked"
    else:
        source_result = read_json(source_dir / "RESULT.json")
        result = normalize_result(round_id, source_result, source_dir)
        target_dir.mkdir(parents=True, exist_ok=True)
        for name, source in artifact_paths(source_dir).items():
            if source.exists():
                target = target_dir / name
                shutil.copy2(source, target)
                copied.append(str(target))
        write_json(target_dir / "RESULT.json", result)
        copied.extend(copy_optional_task_results(source_dir, target_dir))
        task_id = str(result.get("task_id") or round_id)
        removed_stale = remove_stale_round_task_result(round_id, task_id, source_dir, target_dir)
        if removed_stale:
            copied.append(f"removed:{removed_stale}")
        task_result_path = target_dir / "TASK_RESULTS" / f"{task_id}_RESULT.md"
        if not task_result_path.exists():
            write_text(task_result_path, build_task_result(round_id, result, target_dir))
            copied.append(str(task_result_path))
        status = "collected"

    intake_report = {
        "round_id": round_id,
        "status": status,
        "source_dir": str(source_dir),
        "target_dir": str(target_dir),
        "missing_artifacts": missing,
        "copied_artifacts": copied,
        "result_path": str(target_dir / "RESULT.json"),
        "intaked_at": now(),
    }
    write_json(target_dir / "CODEX_RESULT_INTAKE.json", intake_report)
    write_json(resolve_workspace_path(codex_task_root) / round_id / "CODEX_RESULT_INTAKE.json", intake_report)
    return intake_report


def main() -> None:
    parser = argparse.ArgumentParser(description="Intake Codex output artifacts into runtime/results/{ROUND_ID}.")
    parser.add_argument("--round-id", required=True)
    parser.add_argument("--codex-task-root", default=str(DEFAULT_CODEX_TASK_ROOT))
    parser.add_argument("--results-root", default=str(DEFAULT_RESULTS_ROOT))
    args = parser.parse_args()

    result = intake_codex_result(
        round_id=args.round_id,
        codex_task_root=args.codex_task_root,
        results_root=args.results_root,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

