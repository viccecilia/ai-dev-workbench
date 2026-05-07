import json
import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path("runtime/dev_console.db")
LESSONS_DIR = Path("memory/lessons")
PROGRESS_LOG = LESSONS_DIR / "progress_log.jsonl"


def _now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _connect():
    return sqlite3.connect(DB_PATH)


def ensure_lessons_table(conn):
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS lessons_memory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lesson_code TEXT UNIQUE,
            title TEXT,
            problem_pattern TEXT,
            root_cause TEXT,
            solution_pattern TEXT,
            source_round TEXT,
            source_task TEXT,
            severity TEXT,
            reusable_score INTEGER,
            tags TEXT,
            created_at TEXT
        )
        """
    )

    cur.execute("PRAGMA table_info(lessons_memory)")
    existing_cols = {row[1] for row in cur.fetchall()}

    required_cols = {
        "lesson_code": "TEXT UNIQUE",
        "title": "TEXT",
        "problem_pattern": "TEXT",
        "root_cause": "TEXT",
        "solution_pattern": "TEXT",
        "source_round": "TEXT",
        "source_task": "TEXT",
        "severity": "TEXT",
        "reusable_score": "INTEGER",
        "tags": "TEXT",
        "created_at": "TEXT",
    }

    for col, col_type in required_cols.items():
        if col not in existing_cols:
            cur.execute(f"ALTER TABLE lessons_memory ADD COLUMN {col} {col_type}")

    conn.commit()


def ensure_lesson_files():
    LESSONS_DIR.mkdir(parents=True, exist_ok=True)
    if not PROGRESS_LOG.exists():
        PROGRESS_LOG.write_text("", encoding="utf-8")


def write_progress_log(entry: dict):
    ensure_lesson_files()
    with PROGRESS_LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def add_lesson(
    lesson_code: str,
    title: str,
    problem_pattern: str,
    root_cause: str,
    solution_pattern: str,
    source_round: str = "",
    source_task: str = "",
    severity: str = "medium",
    reusable_score: int = 5,
    tags: list[str] | None = None,
):
    if tags is None:
        tags = []

    if not DB_PATH.exists():
        print(f"[ERR] database not found: {DB_PATH}")
        return False

    conn = _connect()

    try:
        ensure_lessons_table(conn)

        cur = conn.cursor()
        created_at = _now()
        tags_json = json.dumps(tags, ensure_ascii=False)

        cur.execute(
            """
            INSERT OR IGNORE INTO lessons_memory(
                lesson_code,
                title,
                problem_pattern,
                root_cause,
                solution_pattern,
                source_round,
                source_task,
                severity,
                reusable_score,
                tags,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                lesson_code,
                title,
                problem_pattern,
                root_cause,
                solution_pattern,
                source_round,
                source_task,
                severity,
                reusable_score,
                tags_json,
                created_at,
            ),
        )

        conn.commit()

        if cur.rowcount == 0:
            print(f"[SKIP] lesson already exists: {lesson_code}")
            return False

        entry = {
            "lesson_code": lesson_code,
            "title": title,
            "problem_pattern": problem_pattern,
            "root_cause": root_cause,
            "solution_pattern": solution_pattern,
            "source_round": source_round,
            "source_task": source_task,
            "severity": severity,
            "reusable_score": reusable_score,
            "tags": tags,
            "created_at": created_at,
        }

        write_progress_log(entry)

        print(f"[LESSON ADDED] {lesson_code}: {title}")
        return True

    finally:
        conn.close()


def add_lesson_0001():
    return add_lesson(
        lesson_code="LESSON-0001",
        title="Python service 必须使用 module 模式运行",
        problem_pattern=(
            "使用 python scripts/xxx.py 运行跨模块 service 时，"
            "容易出现 ModuleNotFoundError: No module named 'scripts.xxx'"
        ),
        root_cause=(
            "Python 将 scripts/ 目录当作当前运行根目录，"
            "导致项目根目录没有作为 package root 加入模块解析路径。"
        ),
        solution_pattern=(
            "统一使用 python -m scripts.xxx 的方式运行 Workbench service。"
        ),
        source_round="R001",
        source_task="TASK-WB-R1-011",
        severity="medium",
        reusable_score=9,
        tags=[
            "python",
            "module-import",
            "workbench-service",
            "anti-pattern",
            "execution-rule",
        ],
    )


def list_lessons():
    if not DB_PATH.exists():
        print(f"[ERR] database not found: {DB_PATH}")
        return []

    conn = _connect()

    try:
        ensure_lessons_table(conn)
        cur = conn.cursor()

        cur.execute(
            """
            SELECT lesson_code, title, severity, reusable_score, created_at
            FROM lessons_memory
            ORDER BY id ASC
            """
        )

        rows = cur.fetchall()

        for row in rows:
            print(
                f"{row[0]} | {row[1]} | severity={row[2]} | "
                f"score={row[3]} | {row[4]}"
            )

        return rows

    finally:
        conn.close()


if __name__ == "__main__":
    add_lesson_0001()
    list_lessons()