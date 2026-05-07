from __future__ import annotations

import json
import zipfile
from datetime import datetime
from pathlib import Path

from scripts.doc_journal_service import write_daily_event, write_milestone_event
from scripts.project_state_service import get_current_project_root
from scripts.workbench_db import run_execute

EXCLUDE_NAMES = {'.git', '.venv', '__pycache__', '.idea', 'node_modules'}


def _iter_files(root: Path):
    for path in root.rglob('*'):
        if any(part in EXCLUDE_NAMES for part in path.parts):
            continue
        if path.is_file():
            yield path


def create_snapshot(project_root: str, snapshot_type: str = 'manual', related_task_code: str = '', note: str = '') -> tuple[str, str]:
    root = Path(project_root)
    snapshots_dir = root / 'snapshots' / ('auto' if snapshot_type == 'auto' else 'manual')
    manifests_dir = root / 'snapshots' / 'manifests'
    snapshots_dir.mkdir(parents=True, exist_ok=True)
    manifests_dir.mkdir(parents=True, exist_ok=True)

    stamp = datetime.now().strftime('%Y-%m-%d_%H%M%S')
    base_name = f"{snapshot_type.upper()}_{stamp}"
    if related_task_code:
        base_name += f"_{related_task_code}"
    zip_path = snapshots_dir / f'{base_name}.zip'
    manifest_path = manifests_dir / f'{base_name}.json'

    files = []
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        for file_path in _iter_files(root):
            rel = file_path.relative_to(root)
            files.append(str(rel))
            zf.write(file_path, rel.as_posix())

    manifest = {
        'snapshot_name': base_name,
        'snapshot_type': snapshot_type,
        'related_task_code': related_task_code,
        'note': note,
        'created_at': datetime.now().isoformat(timespec='seconds'),
        'file_count': len(files),
        'files': files,
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')

    run_execute(
        """
        INSERT INTO snapshot_records(snapshot_name, snapshot_type, related_task_code, note, file_path, manifest_path)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (base_name, snapshot_type, related_task_code, note, str(zip_path), str(manifest_path)),
    )

    write_daily_event(project_root, 'snapshot_created', f'生成快照 {base_name}', note or '手动创建项目快照', task_code=related_task_code, related_path=str(zip_path))
    if snapshot_type == 'milestone':
        write_milestone_event(project_root, base_name, note or '里程碑快照已生成', task_code=related_task_code)
    return str(zip_path), str(manifest_path)
