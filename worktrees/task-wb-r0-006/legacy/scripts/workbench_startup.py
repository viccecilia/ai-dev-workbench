
from __future__ import annotations

from scripts.task_generator import ensure_dev_tasks_table, generate_seed_tasks, save_tasks
from scripts.phase_initializer import ensure_default_phases
from scripts.phase_autobind import autobind_all_phases


def run_startup_bootstrap(task_prefix: str = "TASK-P0-") -> dict:
    ensure_dev_tasks_table()
    tasks = generate_seed_tasks(prefix=task_prefix)
    task_result = save_tasks(tasks)
    phase_result = ensure_default_phases()
    autobind_result = autobind_all_phases()
    return {
        "task_result": task_result,
        "phase_result": phase_result,
        "autobind_result": autobind_result,
    }
