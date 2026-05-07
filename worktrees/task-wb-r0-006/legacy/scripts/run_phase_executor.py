# -*- coding: utf-8 -*-
from __future__ import annotations

import argparse
import inspect
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.phase_switch_service import resolve_phase_code, try_set_db_active_phase
from scripts.executor_logger import write_executor_logs
from scripts.phase_executor import run_phase_executor_once

DEFAULT_PROJECT_ROOT = Path(r"C:\PycharmProjects\pythonProject - 1\planfome")


def _invoke_executor(phase_code: str, project_root: str):
    sig = inspect.signature(run_phase_executor_once)
    kwargs = {}

    if "phase_code" in sig.parameters:
        kwargs["phase_code"] = phase_code
    if "project_root" in sig.parameters:
        kwargs["project_root"] = project_root

    if kwargs:
        return run_phase_executor_once(**kwargs)

    return run_phase_executor_once()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase-code", default="")
    parser.add_argument("--project-root", default=str(DEFAULT_PROJECT_ROOT))
    parser.add_argument("--set-active", action="store_true", help="执行前尝试把该 phase 写为 active")
    args = parser.parse_args()

    phase_code = resolve_phase_code(args.phase_code, default="PHASE-P0")

    active_result = None
    if args.phase_code or args.set_active:
        active_result = try_set_db_active_phase(phase_code)

    inner_result = _invoke_executor(phase_code=phase_code, project_root=str(args.project_root))

    final_result = {
        "phase_code": phase_code,
        "active_phase_set_result": active_result,
        "current_task_code": (inner_result or {}).get("task_code", "") if isinstance(inner_result, dict) else "",
        "result": inner_result,
    }

    log_paths = write_executor_logs(final_result)
    final_result["log_paths"] = log_paths

    print("====== EXECUTOR RESULT ======")
    print(final_result)


if __name__ == "__main__":
    main()
