import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "runtime" / "dev_console.db"

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS code_change_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_code TEXT,
    record_type TEXT NOT NULL DEFAULT 'manual',
    project_root TEXT,
    note TEXT,
    changed_files TEXT,
    scan_run_id INTEGER,
    test_run_ids TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
)
""")

conn.commit()
conn.close()

print("code_change_records 已创建完成")