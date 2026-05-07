import sqlite3
from pathlib import Path

DB = Path("runtime/dev_console.db")

conn = sqlite3.connect(DB)
cur = conn.cursor()

# 任务表
cur.execute("""
CREATE TABLE IF NOT EXISTS tasks(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    module TEXT,
    task_name TEXT,
    status TEXT,
    created_at TEXT,
    finished_at TEXT
)
""")

# 测试表
cur.execute("""
CREATE TABLE IF NOT EXISTS tests(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    module TEXT,
    test_name TEXT,
    result TEXT,
    run_at TEXT
)
""")

# 快照表
cur.execute("""
CREATE TABLE IF NOT EXISTS snapshots(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    version TEXT,
    created_at TEXT,
    note TEXT
)
""")

# 开发日志
cur.execute("""
CREATE TABLE IF NOT EXISTS dev_logs(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    module TEXT,
    action TEXT,
    result TEXT,
    created_at TEXT
)
""")

conn.commit()
conn.close()

print("数据库初始化完成")