from __future__ import annotations

import argparse
import json
import shutil
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REGISTRY_PATH = ROOT / "config" / "target_project_registry.json"


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def read_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def copy_tree(src: Path, dst: Path) -> list[str]:
    copied = []
    dst.mkdir(parents=True, exist_ok=True)

    for item in src.iterdir():
        target = dst / item.name
        if item.is_dir():
            if target.exists():
                shutil.rmtree(target)
            shutil.copytree(item, target)
            copied.append(str(target))
        else:
            shutil.copy2(item, target)
            copied.append(str(target))

    return copied


def import_task_result(task: str, project_key: str | None = None) -> dict:
    registry = read_json(REGISTRY_PATH)

    active_project = project_key or registry.get("active_project")
    projects = registry.get("projects", {})

    if active_project not in projects:
        raise KeyError(f"Project not found in registry: {active_project}")

    project = projects[active_project]
    project_root = Path(project["root"])
    source_dir = project_root / project.get("result_path", "runtime/results") / task
    target_dir = ROOT / "runtime" / "results" / task

    if not source_dir.exists():
        raise FileNotFoundError(f"Target project result folder not found: {source_dir}")

    copied_files = copy_tree(source_dir, target_dir)

    import_log = {
        "task": task,
        "project_key": active_project,
        "project_root": str(project_root),
        "source_dir": str(source_dir),
        "target_dir": str(target_dir),
        "copied_files": copied_files,
        "imported_at": now(),
        "status": "imported"
    }

    log_dir = ROOT / "runtime" / "target_project_imports" / task
    log_dir.mkdir(parents=True, exist_ok=True)

    with (log_dir / "import_log.json").open("w", encoding="utf-8") as f:
        json.dump(import_log, f, ensure_ascii=False, indent=2)

    return import_log


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", required=True)
    parser.add_argument("--project", default=None)
    args = parser.parse_args()

    result = import_task_result(args.task, args.project)

    print("========== TARGET PROJECT RESULT IMPORT COMPLETE ==========")
    print(f"[TASK] {result['task']}")
    print(f"[PROJECT] {result['project_key']}")
    print(f"[SOURCE] {result['source_dir']}")
    print(f"[TARGET] {result['target_dir']}")
    print(f"[FILES] {len(result['copied_files'])}")
    print("[STATUS] imported")


if __name__ == "__main__":
    main()