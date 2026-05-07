from __future__ import annotations

import argparse
import re
from pathlib import Path

from scripts.task_service import add_task


def parse_task_markdown(md_file: str | Path) -> list[dict]:
    path = Path(md_file)
    text = path.read_text(encoding='utf-8')
    lines = text.splitlines()
    tasks: list[dict] = []
    current: dict | None = None
    desc_lines: list[str] = []

    def flush() -> None:
        nonlocal current, desc_lines
        if not current:
            return
        current['description'] = '\n'.join(desc_lines).strip()
        tasks.append(current)
        current = None
        desc_lines = []

    for raw in lines:
        line = raw.rstrip()
        m = re.match(r'^###\s+(TASK-[A-Z0-9\-]+)\s+(.+)$', line)
        if m:
            flush()
            current = {
                'task_code': m.group(1).strip(),
                'title': m.group(2).strip(),
                'priority': 'P1',
                'status': 'pending',
                'agent_type': 'general',
                'related_files': '',
                'tests_to_run': '',
                'done_definition': '',
            }
            continue
        if current is None:
            continue
        for label, key in [('Priority', 'priority'), ('Status', 'status'), ('Agent Type', 'agent_type'), ('Related Files', 'related_files'), ('Tests to Run', 'tests_to_run'), ('Done Definition', 'done_definition')]:
            m = re.match(rf'^\*\*{re.escape(label)}:\*\*\s*(.*)$', line)
            if m:
                current[key] = m.group(1).strip()
                break
        else:
            desc_lines.append(line)
    flush()
    return tasks


def import_tasks_from_markdown(md_file: str | Path, round_code: str = '', blueprint_code: str = '') -> dict:
    tasks = parse_task_markdown(md_file)
    imported = 0
    for task in tasks:
        add_task(
            task_code=task['task_code'],
            title=task['title'],
            round_code=round_code,
            blueprint_code=blueprint_code,
            description=task.get('description', ''),
            priority=task.get('priority', 'P1') or 'P1',
            agent_type=task.get('agent_type', 'general') or 'general',
            related_files=task.get('related_files', ''),
            tests_to_run=task.get('tests_to_run', ''),
            done_definition=task.get('done_definition', ''),
            md_path=str(md_file),
        )
        imported += 1
    return {'file': str(md_file), 'imported_count': imported}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--round', dest='round_code', default='')
    parser.add_argument('--blueprint', dest='blueprint_code', default='WB-V4')
    parser.add_argument('--file', dest='md_file', default='')
    args = parser.parse_args()

    if args.md_file:
        result = import_tasks_from_markdown(args.md_file, round_code=args.round_code, blueprint_code=args.blueprint_code)
        print(result)
        return

    if not args.round_code:
        print('请使用 --round R000 或 --file 指定任务文件')
        return

    round_dir = Path(__file__).resolve().parent.parent / 'tasks' / 'rounds' / args.round_code / 'tasks'
    if not round_dir.exists():
        print(f'round task dir not found: {round_dir}')
        return

    total = 0
    for md in sorted(round_dir.glob('*.md')):
        result = import_tasks_from_markdown(md, round_code=args.round_code, blueprint_code=args.blueprint_code)
        total += result['imported_count']
        print(f"{md.name}: imported {result['imported_count']}")
    print({'round': args.round_code, 'imported_count': total})


if __name__ == '__main__':
    main()
