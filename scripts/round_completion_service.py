import json
import sqlite3
import zipfile
from pathlib import Path
from datetime import datetime

DB_PATH = Path("runtime/dev_console.db")
ARCHIVES_DIR = Path("archives")


def _now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _archive_stamp():
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def _connect():
    return sqlite3.connect(DB_PATH)


def _fetch_all_dict(conn, sql, params=()):
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute(sql, params)
    return [dict(row) for row in cur.fetchall()]


def _fetch_one_dict(conn, sql, params=()):
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute(sql, params)
    row = cur.fetchone()
    return dict(row) if row else None


def _ensure_archive_tables(conn):
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS round_archives (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            round_code TEXT,
            status TEXT,
            archive_dir TEXT,
            manifest_path TEXT,
            created_at TEXT
        )
        """
    )

    conn.commit()


def get_round_tasks(conn, round_code):
    return _fetch_all_dict(
        conn,
        """
        SELECT
            task_code,
            title,
            status,
            priority,
            agent_type,
            owner,
            related_files,
            tests_to_run,
            done_definition
        FROM dev_tasks
        WHERE round_code = ?
        ORDER BY id ASC
        """,
        (round_code,),
    )


def get_verification_runs(conn, round_code):
    return _fetch_all_dict(
        conn,
        """
        SELECT
            task_code,
            result,
            checks_total,
            checks_passed,
            summary,
            created_at
        FROM verification_runs
        WHERE round_code = ?
        ORDER BY id ASC
        """,
        (round_code,),
    )


def get_task_results(conn, round_code):
    return _fetch_all_dict(
        conn,
        """
        SELECT
            task_code,
            status,
            summary,
            files_changed,
            tests_run,
            test_result,
            result_path,
            imported_at
        FROM task_results
        WHERE round_code = ?
        ORDER BY id ASC
        """,
        (round_code,),
    )


def get_lessons(conn):
    try:
        return _fetch_all_dict(
            conn,
            """
            SELECT
                lesson_code,
                title,
                problem_pattern,
                root_cause,
                solution_pattern,
                severity,
                reusable_score,
                tags,
                created_at
            FROM lessons_memory
            ORDER BY id ASC
            """
        )
    except Exception:
        return []


def calculate_round_status(tasks):
    if not tasks:
        return {
            "status": "empty",
            "total": 0,
            "passed": 0,
            "partial": 0,
            "failed": 0,
            "running": 0,
            "queued": 0,
            "pending": 0,
        }

    counts = {}
    for task in tasks:
        status = task.get("status") or "unknown"
        counts[status] = counts.get(status, 0) + 1

    total = len(tasks)
    passed = counts.get("passed", 0)
    partial = counts.get("partial", 0)
    failed = counts.get("failed", 0)
    running = counts.get("running", 0) + counts.get("codex_done", 0) + counts.get("verifying", 0)
    queued = counts.get("queued", 0)
    pending = counts.get("pending", 0)

    if failed > 0:
        status = "failed"
    elif passed == total:
        status = "passed"
    elif partial > 0 and running == 0 and queued == 0 and pending == 0:
        status = "partial_pass"
    elif running > 0 or queued > 0 or pending > 0:
        status = "running"
    else:
        status = "unknown"

    return {
        "status": status,
        "total": total,
        "passed": passed,
        "partial": partial,
        "failed": failed,
        "running": running,
        "queued": queued,
        "pending": pending,
    }


def update_round_status(conn, round_code, status):
    cur = conn.cursor()
    try:
        cur.execute(
            """
            UPDATE dev_rounds
            SET status = ?
            WHERE round_code = ?
            """,
            (status, round_code),
        )
        conn.commit()
    except Exception as e:
        print(f"[WARN] update round status failed: {e}")


def write_round_summary(archive_dir, round_code, status_info, tasks, task_results):
    lines = []

    lines.append(f"# ROUND_SUMMARY")
    lines.append("")
    lines.append(f"## Round")
    lines.append("")
    lines.append(round_code)
    lines.append("")
    lines.append("## Status")
    lines.append("")
    lines.append(f"- status: {status_info['status']}")
    lines.append(f"- total: {status_info['total']}")
    lines.append(f"- passed: {status_info['passed']}")
    lines.append(f"- partial: {status_info['partial']}")
    lines.append(f"- failed: {status_info['failed']}")
    lines.append(f"- running: {status_info['running']}")
    lines.append("")
    lines.append("## Task List")
    lines.append("")
    lines.append("| Task | Title | Status |")
    lines.append("|---|---|---|")
    for task in tasks:
        lines.append(
            f"| {task.get('task_code','')} | {task.get('title','')} | {task.get('status','')} |"
        )

    lines.append("")
    lines.append("## Result Summary")
    lines.append("")
    if not task_results:
        lines.append("No task_results found.")
    else:
        for item in task_results:
            lines.append(f"### {item.get('task_code','')}")
            lines.append("")
            lines.append(f"- status: {item.get('status','')}")
            lines.append(f"- test_result: {item.get('test_result','')}")
            lines.append(f"- summary: {item.get('summary','')}")
            lines.append("")

    path = archive_dir / "ROUND_SUMMARY.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def write_verification_report(archive_dir, round_code, verification_runs):
    lines = []

    lines.append("# ROUND_VERIFICATION_REPORT")
    lines.append("")
    lines.append(f"## Round")
    lines.append("")
    lines.append(round_code)
    lines.append("")
    lines.append("## Verification Runs")
    lines.append("")
    lines.append("| Task | Result | Checks | Summary | Created At |")
    lines.append("|---|---|---|---|---|")

    for item in verification_runs:
        checks = f"{item.get('checks_passed',0)}/{item.get('checks_total',0)}"
        lines.append(
            f"| {item.get('task_code','')} | {item.get('result','')} | {checks} | {item.get('summary','')} | {item.get('created_at','')} |"
        )

    path = archive_dir / "ROUND_VERIFICATION_REPORT.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def write_lessons_tree(archive_dir, lessons):
    lines = []

    lines.append("# ROUND_LESSONS_TREE")
    lines.append("")
    lines.append("## Lessons")
    lines.append("")

    if not lessons:
        lines.append("No lessons found.")
    else:
        for lesson in lessons:
            lines.append(f"### {lesson.get('lesson_code','')} - {lesson.get('title','')}")
            lines.append("")
            lines.append(f"- severity: {lesson.get('severity','')}")
            lines.append(f"- reusable_score: {lesson.get('reusable_score','')}")
            lines.append(f"- problem_pattern: {lesson.get('problem_pattern','')}")
            lines.append(f"- root_cause: {lesson.get('root_cause','')}")
            lines.append(f"- solution_pattern: {lesson.get('solution_pattern','')}")
            lines.append("")

    path = archive_dir / "ROUND_LESSONS_TREE.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def write_manifest(archive_dir, round_code, status_info, files):
    manifest = {
        "archive_id": f"{round_code}_{_archive_stamp()}",
        "round_code": round_code,
        "created_at": _now(),
        "status": status_info["status"],
        "total": status_info["total"],
        "passed": status_info["passed"],
        "partial": status_info["partial"],
        "failed": status_info["failed"],
        "files": [str(Path(f).name) for f in files],
        "can_rollback": status_info["status"] == "passed",
    }

    path = archive_dir / "MANIFEST.json"
    path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def make_changed_only_zip(archive_dir, task_results):
    zip_path = archive_dir / "SOURCE_CHANGED_ONLY.zip"

    changed_files = []

    for item in task_results:
        raw = item.get("files_changed") or "[]"
        try:
            files = json.loads(raw)
            if isinstance(files, list):
                changed_files.extend(files)
        except Exception:
            pass

    seen = set()
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for file_path in changed_files:
            p = Path(file_path)
            if str(p) in seen:
                continue
            seen.add(str(p))

            if p.exists() and p.is_file():
                z.write(p, p)

    return zip_path


def write_changed_only_md(archive_dir, task_results):
    lines = []

    lines.append("# SOURCE_CHANGED_ONLY 说明")
    lines.append("")
    lines.append("## 本轮改动文件")
    lines.append("")
    lines.append("| Task | File |")
    lines.append("|---|---|")

    has_any = False

    for item in task_results:
        task_code = item.get("task_code", "")
        raw = item.get("files_changed") or "[]"
        try:
            files = json.loads(raw)
            if isinstance(files, list):
                for f in files:
                    has_any = True
                    lines.append(f"| {task_code} | {f} |")
        except Exception:
            pass

    if not has_any:
        lines.append("| - | No changed files recorded |")

    path = archive_dir / "SOURCE_CHANGED_ONLY.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def complete_round(round_code):
    if not DB_PATH.exists():
        print(f"[ERR] database not found: {DB_PATH}")
        return None

    conn = _connect()

    try:
        _ensure_archive_tables(conn)

        tasks = get_round_tasks(conn, round_code)
        status_info = calculate_round_status(tasks)

        update_round_status(conn, round_code, status_info["status"])

        archive_dir = ARCHIVES_DIR / f"{round_code}_review_package"
        archive_dir.mkdir(parents=True, exist_ok=True)

        verification_runs = get_verification_runs(conn, round_code)
        task_results = get_task_results(conn, round_code)
        lessons = get_lessons(conn)

        files = []

        files.append(write_round_summary(archive_dir, round_code, status_info, tasks, task_results))
        files.append(write_verification_report(archive_dir, round_code, verification_runs))
        files.append(write_lessons_tree(archive_dir, lessons))
        files.append(write_changed_only_md(archive_dir, task_results))

        changed_zip = make_changed_only_zip(archive_dir, task_results)
        files.append(changed_zip)

        manifest_path = write_manifest(archive_dir, round_code, status_info, files)
        files.append(manifest_path)

        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO round_archives(
                round_code,
                status,
                archive_dir,
                manifest_path,
                created_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                round_code,
                status_info["status"],
                str(archive_dir),
                str(manifest_path),
                _now(),
            ),
        )
        conn.commit()

        print(f"[ROUND COMPLETED] {round_code}")
        print(f"[STATUS] {status_info}")
        print(f"[ARCHIVE] {archive_dir}")

        return {
            "round_code": round_code,
            "status": status_info,
            "archive_dir": str(archive_dir),
        }

    finally:
        conn.close()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--round", dest="round_code", default="R000")

    args = parser.parse_args()

    complete_round(args.round_code)