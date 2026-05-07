from __future__ import annotations

from pathlib import Path
import re

from scripts.project_state_service import get_current_project_root
from scripts.task_service import get_task_by_code
from scripts.workbench_db import run_query


def _split_items(text: str) -> list[str]:
    if not text:
        return []
    raw = re.split(r'[\n,;]+', text)
    return [x.strip().strip('`').lstrip('-').strip() for x in raw if x.strip()]


def _latest_scan_file_hashes() -> dict[str, str]:
    rows = run_query('SELECT id FROM repo_scan_runs ORDER BY id DESC LIMIT 1')
    if not rows:
        return {}
    scan_id = int(rows[0]['id'])
    files = run_query('SELECT relative_path, absolute_path, file_hash FROM repo_file_index WHERE scan_run_id=?', (scan_id,))
    return {str(r['relative_path']): str(r['file_hash']) for r in files}


def _project_text(project_root: Path) -> str:
    parts = []
    for path in project_root.rglob('*'):
        if path.is_file() and path.suffix.lower() in {'.py', '.sql', '.md', '.json'}:
            try:
                parts.append(path.read_text(encoding='utf-8', errors='ignore'))
            except Exception:
                pass
    return '\n'.join(parts)


def assess_task_completion(task_code: str) -> dict:
    task = get_task_by_code(task_code)
    if not task:
        return {'ok': False, 'score': 0, 'checks': [{'name': 'task_exists', 'result': 'failed', 'detail': '任务不存在'}]}
    project_root = Path(get_current_project_root() or '.')
    checks = []
    score = 0
    total = 0

    related_files = _split_items(task.get('related_files', ''))
    file_hashes = _latest_scan_file_hashes()
    for rel in related_files:
        total += 1
        exists = False
        if rel in file_hashes:
            exists = True
        elif project_root.exists() and (project_root / rel).exists():
            exists = True
        checks.append({'name': f'file:{rel}', 'result': 'passed' if exists else 'warning', 'detail': '已发现' if exists else '未发现'})
        if exists:
            score += 1

    related_tables = _split_items(task.get('related_tables', ''))
    all_text = _project_text(project_root) if project_root.exists() else ''
    for term in related_tables:
        total += 1
        found = term in all_text
        checks.append({'name': f'table:{term}', 'result': 'passed' if found else 'warning', 'detail': '代码或文档中已发现' if found else '尚未发现'})
        if found:
            score += 1

    test_rows = run_query('SELECT result, test_name, executed_at FROM test_runs WHERE task_code=? ORDER BY id DESC LIMIT 5', (task_code,))
    total += 1
    if test_rows and any(r['result'] == 'passed' for r in test_rows):
        checks.append({'name': 'tests', 'result': 'passed', 'detail': f'最近 {len(test_rows)} 次测试中已有通过记录'})
        score += 1
    else:
        checks.append({'name': 'tests', 'result': 'warning', 'detail': '暂无通过测试，请至少执行一次验证'})

    log_rows = run_query('SELECT COUNT(*) as cnt FROM dev_task_logs WHERE task_code=?', (task_code,))
    total += 1
    log_count = int(log_rows[0]['cnt']) if log_rows else 0
    checks.append({'name': 'task_logs', 'result': 'passed' if log_count > 0 else 'warning', 'detail': f'任务日志 {log_count} 条'})
    if log_count > 0:
        score += 1

    percent = round((score / total) * 100, 1) if total else 0.0
    ok = percent >= 70.0
    return {
        'ok': ok,
        'score': percent,
        'checks': checks,
        'summary': f'完成度 {percent}%（{score}/{total}）',
    }
