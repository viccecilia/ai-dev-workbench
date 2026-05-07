import json
import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path("runtime/dev_console.db")
WORKTREES_DIR = Path("worktrees")
BLUEPRINT_DIR = Path("memory/blueprint")


def _connect():
    return sqlite3.connect(DB_PATH)


def _now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def get_task(task_code):
    conn = _connect()
    try:
        cur = conn.cursor()
        cur.execute(
            '''
            SELECT task_code, title, description, round_code, status
            FROM dev_tasks
            WHERE task_code = ?
            LIMIT 1
            ''',
            (task_code,)
        )
        row = cur.fetchone()
        if not row:
            return None

        return {
            "task_code": row[0],
            "title": row[1],
            "description": row[2],
            "round_code": row[3],
            "status": row[4]
        }
    finally:
        conn.close()


def get_relevant_lessons(limit=5):
    conn = _connect()
    try:
        cur = conn.cursor()
        cur.execute(
            '''
            SELECT lesson_code, title, solution_pattern, tags
            FROM lessons_memory
            ORDER BY reusable_score DESC, id ASC
            LIMIT ?
            ''',
            (limit,)
        )

        rows = cur.fetchall()

        return [
            {
                "lesson_code": r[0],
                "title": r[1],
                "solution_pattern": r[2],
                "tags": r[3]
            }
            for r in rows
        ]
    finally:
        conn.close()


def load_blueprint_summary():
    fp = BLUEPRINT_DIR / "task_registry.json"

    if not fp.exists():
        return {
            "message": "task_registry.json not found"
        }

    try:
        return json.loads(fp.read_text(encoding="utf-8"))
    except Exception as e:
        return {
            "message": f"blueprint load failed: {e}"
        }


def build_context(task_code):
    task = get_task(task_code)

    if not task:
        print(f"[ERR] task not found: {task_code}")
        return False

    lessons = get_relevant_lessons()
    blueprint = load_blueprint_summary()

    worktree = WORKTREES_DIR / task_code.lower()
    worktree.mkdir(parents=True, exist_ok=True)

    context_file = worktree / "CODEX_CONTEXT.md"

    lines = []

    lines.append(f"# CODEX CONTEXT")
    lines.append("")
    lines.append(f"Generated At: {_now()}")
    lines.append("")

    lines.append("## Current Task")
    lines.append(f"- task_code: {task['task_code']}")
    lines.append(f"- title: {task['title']}")
    lines.append(f"- description: {task['description']}")
    lines.append(f"- round_code: {task['round_code']}")
    lines.append("")

    lines.append("## Relevant Lessons")
    for lesson in lessons:
        lines.append(
            f"- {lesson['lesson_code']} | "
            f"{lesson['title']} | "
            f"{lesson['solution_pattern']}"
        )

    lines.append("")
    lines.append("## Blueprint Summary")
    lines.append("```json")
    lines.append(json.dumps(blueprint, ensure_ascii=False, indent=2))
    lines.append("```")
    lines.append("")

    lines.append("## Execution Rules")
    lines.append("- Avoid duplicate imports")
    lines.append("- Run verification after code changes")
    lines.append("- Write result.json after task completion")
    lines.append("- Use python -m scripts.xxx for services")
    lines.append("")

    context_file.write_text(
        "\n".join(lines),
        encoding="utf-8"
    )

    print(f"[CONTEXT BUILT] {context_file}")
    return True


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print(
            "Usage: python -m scripts.context_builder_service TASK_CODE"
        )
    else:
        build_context(sys.argv[1])