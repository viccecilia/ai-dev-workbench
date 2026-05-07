from __future__ import annotations

import hashlib
from pathlib import Path

from scripts.doc_journal_service import write_daily_event
from scripts.workbench_db import run_execute, run_query

EXCLUDE_NAMES = {'.git', '.venv', '__pycache__', '.idea', 'node_modules', 'snapshots'}


def file_hash(path: Path) -> str:
    h = hashlib.md5()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(8192), b''):
            h.update(chunk)
    return h.hexdigest()


def scan_repo(project_root: str, docs_root: str = '') -> int:
    root = Path(project_root)
    run_id = run_execute(
        'INSERT INTO repo_scan_runs(project_root, docs_root, scan_status) VALUES (?, ?, ?)',
        (str(root), str(docs_root or ''), 'running'),
    )
    files = []
    for path in root.rglob('*'):
        if any(part in EXCLUDE_NAMES for part in path.parts):
            continue
        if path.is_file():
            rel = path.relative_to(root).as_posix()
            stat = path.stat()
            files.append((run_id, rel, str(path), path.suffix.lower(), stat.st_size, int(stat.st_mtime), file_hash(path)))
    for row in files:
        run_execute(
            'INSERT INTO repo_file_index(scan_run_id, relative_path, absolute_path, file_ext, file_size, mtime_epoch, file_hash) VALUES (?, ?, ?, ?, ?, ?, ?)',
            row,
        )

    prev_rows = run_query(
        'SELECT id FROM repo_scan_runs WHERE project_root = ? AND id < ? ORDER BY id DESC LIMIT 1',
        (str(root), run_id),
    )
    prev_id = int(prev_rows[0]['id']) if prev_rows else 0
    prev_map = {}
    if prev_id:
        for r in run_query('SELECT relative_path, file_hash FROM repo_file_index WHERE scan_run_id = ?', (prev_id,)):
            prev_map[str(r['relative_path'])] = str(r['file_hash'])
    curr_map = {rel: h for _, rel, _, _, _, _, h in files}

    added = sorted(set(curr_map) - set(prev_map))
    deleted = sorted(set(prev_map) - set(curr_map))
    changed = sorted([p for p in curr_map.keys() & prev_map.keys() if curr_map[p] != prev_map[p]])

    def add_check(check_type: str, check_name: str, result: str, summary: str):
        run_execute(
            'INSERT INTO spec_checks(scan_run_id, check_type, check_name, result, summary) VALUES (?, ?, ?, ?, ?)',
            (run_id, check_type, check_name, result, summary),
        )

    expected_paths = ['docs', 'tasks', 'tests', 'snapshots', 'runtime', 'scripts', 'ui', 'changelog/daily', 'changelog/milestones']
    for rel in expected_paths:
        path = root / rel
        exists = path.exists()
        add_check('dir_exists', rel, 'passed' if exists else 'failed', f"{rel} {'存在' if exists else '缺失'}")

    key_terms = ['orders', 'order_pool', 'dispatch_assignments', 'order_execution_events', 'carrier_settlements']
    text_blobs = []
    for rel in curr_map:
        if rel.endswith(('.py', '.md', '.sql', '.json')):
            try:
                text_blobs.append((root / rel).read_text(encoding='utf-8', errors='ignore'))
            except Exception:
                pass
    all_text = '\n'.join(text_blobs)
    for term in key_terms:
        found = term in all_text
        add_check('dada_term', term, 'passed' if found else 'warning', f"关键词 {term} {'已发现' if found else '未发现'}")

    if added:
        body = '检测到新增文件：\n' + '\n'.join([f'- `{p}`' for p in added[:50]])
        write_daily_event(str(root), 'new_files_detected', f'扫描发现新增文件 {len(added)} 个', body)
        for p in added:
            if '/page' in p or p.endswith('_page.py') or p.startswith('ui/'):
                write_daily_event(str(root), 'new_page_detected', f'发现新页面文件：{Path(p).name}', f'路径：`{p}`', related_path=p)
    if changed:
        body = '检测到变更文件：\n' + '\n'.join([f'- `{p}`' for p in changed[:50]])
        write_daily_event(str(root), 'changed_files_detected', f'扫描发现变更文件 {len(changed)} 个', body)

    run_execute(
        'UPDATE repo_scan_runs SET scan_finished_at=CURRENT_TIMESTAMP, scan_status=?, file_count=?, added_count=?, changed_count=?, deleted_count=? WHERE id=?',
        ('done', len(files), len(added), len(changed), len(deleted), run_id),
    )
    return run_id
