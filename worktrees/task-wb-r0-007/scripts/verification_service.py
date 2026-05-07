from __future__ import annotations

import json
import py_compile
import subprocess
from pathlib import Path

from scripts.task_service import get_task_by_code, update_task_status
from scripts.task_queue_service import mark_task_finished
from scripts.workbench_db import run_execute


def _check_python_files(project_root: Path, related_files: list[str]) -> list[dict]:
    results = []
    for rel in related_files:
        rel = rel.strip()
        if not rel or not rel.endswith('.py'):
            continue
        target = project_root / rel
        if not target.exists():
            results.append({'name': f'file:{rel}', 'ok': False, 'message': 'file_not_found'})
            continue
        try:
            py_compile.compile(str(target), doraise=True)
            results.append({'name': f'file:{rel}', 'ok': True, 'message': 'syntax_ok'})
        except Exception as exc:
            results.append({'name': f'file:{rel}', 'ok': False, 'message': str(exc)})
    return results


def _run_test_commands(project_root: Path, commands: list[str]) -> list[dict]:
    results = []
    for cmd in commands:
        cmd = cmd.strip()
        if not cmd:
            continue
        proc = subprocess.run(cmd, shell=True, cwd=str(project_root), capture_output=True, text=True)
        results.append({'name': cmd, 'ok': proc.returncode == 0, 'message': (proc.stderr or proc.stdout)[-500:]})
    return results


def verify_task(project_root: str | Path, task_code: str) -> dict:
    task = get_task_by_code(task_code)
    if not task:
        raise ValueError(f'task not found: {task_code}')
    update_task_status(task_code, 'verifying')
    root = Path(project_root)
    related_files = [p.strip() for p in str(task.get('related_files') or '').replace(';', ',').split(',') if p.strip()]
    test_commands = [line.strip() for line in str(task.get('tests_to_run') or '').splitlines() if line.strip()]
    checks = []
    checks.extend(_check_python_files(root, related_files))
    checks.extend(_run_test_commands(root, test_commands))
    passed = sum(1 for c in checks if c['ok'])
    total = len(checks)
    if total == 0:
        result = 'partial'
        summary = 'no checks configured'
    elif passed == total:
        result = 'passed'
        summary = f'{passed}/{total} checks passed'
    elif passed > 0:
        result = 'partial'
        summary = f'{passed}/{total} checks passed'
    else:
        result = 'failed'
        summary = f'{passed}/{total} checks passed'
    run_execute(
        'INSERT INTO verification_runs(task_code, round_code, result, checks_total, checks_passed, summary, detail_json) VALUES (?, ?, ?, ?, ?, ?, ?)',
        (task_code, task.get('round_code', ''), result, total, passed, summary, json.dumps(checks, ensure_ascii=False)),
    )
    mark_task_finished(task_code, result)
    return {'task_code': task_code, 'result': result, 'checks_total': total, 'checks_passed': passed, 'summary': summary, 'checks': checks}
