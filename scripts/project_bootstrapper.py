from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PROJECTS_ROOT = ROOT / "workbench_projects"
DEFAULT_PROJECT_ID = "workbench_self"

PROJECT_RUNTIME_DIRS = [
    "results",
    "project_state",
    "goal_state",
    "verification",
    "decision",
    "iteration_loop",
    "execution_engine",
    "observer",
]

PROJECT_MEMORY_DIRS = [
    "blueprint",
    "structure",
]

PROJECT_STATE_FILES = [
    "PROJECT_PROGRESS.json",
    "PROJECT_BLUEPRINT_STATUS.md",
    "CURRENT_PHASE.json",
    "ROUND_STRATEGY.json",
]


def resolve_workspace_path(path: str | Path) -> Path:
    value = Path(path)
    return value if value.is_absolute() else ROOT / value


def write_json(path: str | Path, data: dict[str, Any]) -> None:
    target = resolve_workspace_path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def ensure_project_dirs(project_root: Path) -> list[str]:
    created: list[str] = []
    for relative in ["memory", "workbench_execution_queue", "runtime"]:
        target = project_root / relative
        target.mkdir(parents=True, exist_ok=True)
        created.append(str(target))
    for relative in PROJECT_MEMORY_DIRS:
        target = project_root / "memory" / relative
        target.mkdir(parents=True, exist_ok=True)
        created.append(str(target))
    for relative in PROJECT_RUNTIME_DIRS:
        target = project_root / "runtime" / relative
        target.mkdir(parents=True, exist_ok=True)
        created.append(str(target))
    return created


def project_profile(project_id: str) -> dict[str, Any]:
    return {
        "project_id": project_id,
        "project_name": "Workbench Self Development" if project_id == DEFAULT_PROJECT_ID else project_id,
        "project_type": "workbench_system" if project_id == DEFAULT_PROJECT_ID else "external_project",
        "status": "active",
        "created_by": "workbench",
        "runtime_root": "runtime",
        "queue_root": "workbench_execution_queue",
    }


def copy_file_if_exists(
    source: Path,
    target: Path,
    copied: list[str],
    missing: list[str],
    skipped: list[str],
    overwrite: bool = False,
) -> None:
    if not source.exists():
        missing.append(str(source))
        return
    if target.exists() and not overwrite:
        skipped.append(str(target))
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
    copied.append(str(target))


def latest_result_dirs(results_root: Path, limit: int = 3) -> list[Path]:
    if not results_root.exists():
        return []
    directories = [path for path in results_root.iterdir() if path.is_dir() and path.name.startswith("ROUND-")]
    return sorted(directories, key=lambda path: (path.stat().st_mtime, path.name))[-limit:]


def copy_tree(
    source: Path,
    target: Path,
    copied: list[str],
    missing: list[str],
    skipped: list[str],
    overwrite: bool = False,
) -> None:
    if not source.exists():
        missing.append(str(source))
        return
    if target.exists() and not overwrite:
        skipped.append(str(target))
        return
    if target.exists() and overwrite:
        shutil.rmtree(target)
    shutil.copytree(source, target)
    copied.append(str(target))


def bootstrap_project(
    project_id: str = DEFAULT_PROJECT_ID,
    projects_root: str | Path = DEFAULT_PROJECTS_ROOT,
    source_runtime: str | Path = ROOT / "runtime",
    source_queue: str | Path = ROOT / "workbench_execution_queue" / "queue.json",
    latest_results_limit: int = 3,
    overwrite: bool = False,
) -> dict[str, Any]:
    projects_root = resolve_workspace_path(projects_root)
    source_runtime = resolve_workspace_path(source_runtime)
    source_queue = resolve_workspace_path(source_queue)
    project_root = projects_root / project_id
    copied: list[str] = []
    missing: list[str] = []
    skipped: list[str] = []
    created_dirs = ensure_project_dirs(project_root)

    profile_path = project_root / "PROJECT_PROFILE.json"
    if profile_path.exists() and not overwrite:
        skipped.append(str(profile_path))
    else:
        write_json(profile_path, project_profile(project_id))
        copied.append(str(profile_path))

    copy_file_if_exists(
        source_queue,
        project_root / "workbench_execution_queue" / "queue.json",
        copied,
        missing,
        skipped,
        overwrite=overwrite,
    )

    for filename in PROJECT_STATE_FILES:
        copy_file_if_exists(
            source_runtime / "project_state" / filename,
            project_root / "runtime" / "project_state" / filename,
            copied,
            missing,
            skipped,
            overwrite=overwrite,
        )

    for result_dir in latest_result_dirs(source_runtime / "results", limit=latest_results_limit):
        copy_tree(
            result_dir,
            project_root / "runtime" / "results" / result_dir.name,
            copied,
            missing,
            skipped,
            overwrite=overwrite,
        )

    return {
        "status": "bootstrapped",
        "project_id": project_id,
        "project_root": str(project_root),
        "created_dirs": created_dirs,
        "copied": copied,
        "missing": missing,
        "skipped": skipped,
        "source_runtime_preserved": source_runtime.exists(),
        "source_queue_preserved": source_queue.exists(),
        "mode": "copy_only",
        "overwrite": overwrite,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Bootstrap a Workbench project workspace without moving legacy files.")
    parser.add_argument("--project-id", default=DEFAULT_PROJECT_ID)
    parser.add_argument("--projects-root", default=str(DEFAULT_PROJECTS_ROOT))
    parser.add_argument("--source-runtime", default=str(ROOT / "runtime"))
    parser.add_argument("--source-queue", default=str(ROOT / "workbench_execution_queue" / "queue.json"))
    parser.add_argument("--latest-results-limit", type=int, default=3)
    parser.add_argument("--overwrite", action="store_true", help="Overwrite files already present in the project workspace.")
    args = parser.parse_args()

    result = bootstrap_project(
        project_id=args.project_id,
        projects_root=args.projects_root,
        source_runtime=args.source_runtime,
        source_queue=args.source_queue,
        latest_results_limit=args.latest_results_limit,
        overwrite=args.overwrite,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
