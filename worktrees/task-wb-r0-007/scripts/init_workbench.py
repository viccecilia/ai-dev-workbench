from __future__ import annotations

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from scripts.create_self_dev_tables import ensure_tables


def create_dirs() -> None:
    for rel in [
        'docs/blueprint', 'docs/books', 'docs/rules', 'docs/swimlane', 'docs/architecture',
        'tasks/inbox', 'tasks/rounds', 'tasks/templates', 'tasks/archive',
        'runtime/logs', 'runtime/reports', 'runtime/state',
        'reports', 'exports/reports', 'exports/task_exports', 'exports/test_reports',
        'snapshots/auto', 'snapshots/manual', 'snapshots/manifests',
        'legacy/scripts', 'legacy/ui', 'legacy/tasks'
    ]:
        (BASE_DIR / rel).mkdir(parents=True, exist_ok=True)


def main() -> None:
    create_dirs()
    ensure_tables()
    print('Workbench V4 Slim initialized at', BASE_DIR)


if __name__ == '__main__':
    main()
