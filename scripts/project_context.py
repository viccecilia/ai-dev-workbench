from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CURRENT_PROJECT_PATH = ROOT / "runtime" / "project_state" / "CURRENT_PROJECT.json"
DEFAULT_PROJECTS_ROOT = ROOT / "workbench_projects"
DEFAULT_PROJECT_ID = "workbench_self"


def resolve_workspace_path(path: str | Path) -> Path:
    value = Path(path)
    return value if value.is_absolute() else ROOT / value


def read_json(path: str | Path, default: Any | None = None) -> Any:
    target = resolve_workspace_path(path)
    if not target.exists():
        return {} if default is None else default
    try:
        return json.loads(target.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError:
        return {} if default is None else default


def project_id_from_state(current_project_path: str | Path = DEFAULT_CURRENT_PROJECT_PATH) -> str:
    state = read_json(current_project_path, default={})
    if not isinstance(state, dict):
        return DEFAULT_PROJECT_ID
    return str(state.get("project_id") or DEFAULT_PROJECT_ID).strip() or DEFAULT_PROJECT_ID


def legacy_self_context(project_id: str) -> dict[str, str]:
    return {
        "project_id": project_id,
        "project_root": str(ROOT),
        "project_runtime": str(ROOT / "runtime"),
        "project_queue": str(ROOT / "workbench_execution_queue" / "queue.json"),
        "project_results": str(ROOT / "runtime" / "results"),
        "project_state": str(ROOT / "runtime" / "project_state"),
        "project_goal_state": str(ROOT / "runtime" / "goal_state"),
        "project_verification": str(ROOT / "runtime" / "verification"),
        "project_decision": str(ROOT / "runtime" / "decision"),
        "project_iteration_loop": str(ROOT / "runtime" / "iteration_loop"),
        "project_execution_engine": str(ROOT / "runtime" / "execution_engine"),
        "project_observer": str(ROOT / "runtime" / "observer"),
        "compatibility_mode": "legacy_root",
    }


def workspace_project_context(project_id: str, projects_root: str | Path = DEFAULT_PROJECTS_ROOT) -> dict[str, str]:
    project_root = resolve_workspace_path(projects_root) / project_id
    runtime = project_root / "runtime"
    return {
        "project_id": project_id,
        "project_root": str(project_root),
        "project_runtime": str(runtime),
        "project_queue": str(project_root / "workbench_execution_queue" / "queue.json"),
        "project_results": str(runtime / "results"),
        "project_state": str(runtime / "project_state"),
        "project_goal_state": str(runtime / "goal_state"),
        "project_verification": str(runtime / "verification"),
        "project_decision": str(runtime / "decision"),
        "project_iteration_loop": str(runtime / "iteration_loop"),
        "project_execution_engine": str(runtime / "execution_engine"),
        "project_observer": str(runtime / "observer"),
        "compatibility_mode": "project_workspace",
    }


def get_project_context(
    current_project_path: str | Path = DEFAULT_CURRENT_PROJECT_PATH,
    projects_root: str | Path = DEFAULT_PROJECTS_ROOT,
    prefer_legacy_self: bool = True,
) -> dict[str, str]:
    project_id = project_id_from_state(current_project_path)
    if project_id == DEFAULT_PROJECT_ID and prefer_legacy_self:
        return legacy_self_context(project_id)
    return workspace_project_context(project_id, projects_root=projects_root)


def main() -> None:
    parser = argparse.ArgumentParser(description="Resolve the active Workbench project context.")
    parser.add_argument("--current-project-path", default=str(DEFAULT_CURRENT_PROJECT_PATH))
    parser.add_argument("--projects-root", default=str(DEFAULT_PROJECTS_ROOT))
    parser.add_argument("--workspace-self", action="store_true", help="Resolve workbench_self to workbench_projects/workbench_self instead of legacy root paths.")
    args = parser.parse_args()

    context = get_project_context(
        current_project_path=args.current_project_path,
        projects_root=args.projects_root,
        prefer_legacy_self=not args.workspace_self,
    )
    print(json.dumps(context, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
