from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Optional

from scripts.workbench_db import run_execute


def ensure_doc_tree(project_root: Path) -> None:
    for rel in [
        'docs',
        'changelog',
        'changelog/daily',
        'changelog/milestones',
        'changelog/decisions',
    ]:
        (project_root / rel).mkdir(parents=True, exist_ok=True)


def _daily_file(project_root: Path, dt: Optional[datetime] = None) -> Path:
    ensure_doc_tree(project_root)
    now = dt or datetime.now()
    return project_root / 'changelog' / 'daily' / f"{now:%Y-%m-%d}.md"


def _milestone_file(project_root: Path, slug: str, dt: Optional[datetime] = None) -> Path:
    ensure_doc_tree(project_root)
    now = dt or datetime.now()
    return project_root / 'changelog' / 'milestones' / f"{now:%Y-%m-%d}_{slug}.md"


def _append_markdown(path: Path, title: str, body: str) -> None:
    if not path.exists():
        path.write_text(f"# {path.stem}\n\n", encoding='utf-8')
    with path.open('a', encoding='utf-8') as f:
        f.write(title)
        f.write('\n\n')
        f.write(body.strip())
        f.write('\n\n')


def log_doc_sync(project_root: str, event_type: str, target_path: str, summary: str) -> None:
    run_execute(
        """
        INSERT INTO doc_sync_records(project_root, event_type, target_path, summary)
        VALUES (?, ?, ?, ?)
        """,
        (project_root, event_type, target_path, summary),
    )


def write_daily_event(
    project_root: str,
    event_type: str,
    title: str,
    body: str,
    task_code: str = '',
    related_path: str = '',
) -> str:
    root = Path(project_root)
    daily_path = _daily_file(root)
    now = datetime.now()
    meta = [
        f"- 时间：{now:%Y-%m-%d %H:%M:%S}",
        f"- 事件：{event_type}",
    ]
    if task_code:
        meta.append(f"- 任务：{task_code}")
    if related_path:
        meta.append(f"- 相关路径：`{related_path}`")
    content = '\n'.join(meta) + f"\n\n{body.strip()}"
    heading = f"## {now:%H:%M:%S}｜{title.strip()}"
    _append_markdown(daily_path, heading, content)
    log_doc_sync(project_root, event_type, str(daily_path), title)
    return str(daily_path)


def write_milestone_event(project_root: str, title: str, body: str, task_code: str = '') -> str:
    root = Path(project_root)
    slug = title.replace(' ', '_').replace('/', '_')[:40]
    file_path = _milestone_file(root, slug)
    now = datetime.now()
    lines = [
        f"# {title}",
        '',
        f"- 时间：{now:%Y-%m-%d %H:%M:%S}",
    ]
    if task_code:
        lines.append(f"- 任务：{task_code}")
    lines += ['', body.strip(), '']
    file_path.write_text('\n'.join(lines), encoding='utf-8')
    log_doc_sync(project_root, 'milestone', str(file_path), title)
    return str(file_path)
