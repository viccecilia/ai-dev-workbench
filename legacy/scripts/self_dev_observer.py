# -*- coding: utf-8 -*-
"""
Self-Dev Observer
- 自动扫描最近执行结果 / 报告 / 日志
- 规则化识别常见问题模式
- 自动写入 incident_logs
- 自动生成给 workbench 的自身升级建议
"""

from __future__ import annotations

import json
import re
import sqlite3
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import List, Optional

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "runtime" / "dev_console.db"

SOURCE_CANDIDATES = [
    ROOT / "runtime" / "latest_executor_result.json",
    ROOT / "runtime" / "latest_phase_result.json",
    ROOT / "runtime" / "runtime_logs.txt",
]

SOURCE_DIRS = [
    ROOT / "reports",
    ROOT / "exports" / "reports",
    ROOT / "exports" / "test_reports",
]


@dataclass
class ProblemRule:
    contains: List[str]
    problem_category: str
    title: str
    recommended_solution: str
    workbench_upgrade: str


PROBLEM_RULES = [
    ProblemRule(
        contains=["no such table"],
        problem_category="missing_table",
        title="缺失数据表",
        recommended_solution="检查当前连接数据库路径，并执行表初始化/迁移脚本。",
        workbench_upgrade="在首页增加数据库路径与表结构真值显示，避免误连空库。",
    ),
    ProblemRule(
        contains=["no such column"],
        problem_category="schema_mismatch",
        title="表结构不匹配",
        recommended_solution="执行迁移脚本，为旧表补齐缺失字段；不要重建总库。",
        workbench_upgrade="给升级脚本增加 ensure + migrate 能力。",
    ),
    ProblemRule(
        contains=["database is locked"],
        problem_category="sqlite_write_contention",
        title="SQLite 写冲突",
        recommended_solution="缩短连接持有时间，统一写入口，避免多处同时写库。",
        workbench_upgrade="增加数据库写冲突经验模式与推荐方案。",
    ),
    ProblemRule(
        contains=["UNIQUE constraint failed"],
        problem_category="unique_constraint_conflict",
        title="唯一键冲突",
        recommended_solution="检查是否重复插入种子数据，优先自动编号或插入前查重。",
        workbench_upgrade="把录入逻辑改成自动编号 + duplicate-check，减少原始 SQL 报错。",
    ),
    ProblemRule(
        contains=["StreamlitDuplicateElementKey", "duplicate key"],
        problem_category="streamlit_duplicate_key",
        title="Streamlit 重复 key",
        recommended_solution="统一 key 生成规则，避免多个组件复用同一个 key。",
        workbench_upgrade="沉淀统一 key 命名规则到方案库。",
    ),
]


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def table_exists(conn: sqlite3.Connection, table_name: str) -> bool:
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table_name,))
    return cur.fetchone() is not None


def ensure_min_tables(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS incident_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            incident_id TEXT UNIQUE,
            project_name TEXT,
            module_name TEXT,
            file_path TEXT,
            error_text TEXT,
            problem_code TEXT,
            trigger_context TEXT,
            impact_scope TEXT,
            resolved_solution_code TEXT,
            resolution_result TEXT,
            resolved_at TEXT,
            created_at TEXT
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS workbench_self_improvements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            improvement_code TEXT UNIQUE,
            source_type TEXT,
            source_incident_id TEXT,
            title TEXT NOT NULL,
            description TEXT,
            improvement_type TEXT,
            target_file TEXT,
            status TEXT,
            expected_gain TEXT,
            implemented_at TEXT,
            created_at TEXT,
            updated_at TEXT
        )
        """
    )


def latest_files(limit: int = 8) -> List[Path]:
    files: List[Path] = []
    for p in SOURCE_CANDIDATES:
        if p.exists():
            files.append(p)
    for d in SOURCE_DIRS:
        if d.exists():
            for ext in ("*.md", "*.json", "*.txt", "*.log"):
                files.extend(d.rglob(ext))
    files = sorted(set(files), key=lambda p: p.stat().st_mtime, reverse=True)
    return files[:limit]


def read_text(path: Path) -> str:
    try:
        if path.suffix.lower() == ".json":
            obj = json.loads(path.read_text(encoding="utf-8", errors="ignore"))
            return json.dumps(obj, ensure_ascii=False, indent=2)
        return path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return ""


def detect_rule(text: str) -> Optional[ProblemRule]:
    lower = text.lower()
    for rule in PROBLEM_RULES:
        if all(token.lower() in lower for token in rule.contains[:1]) and any(token.lower() in lower for token in rule.contains):
            return rule
    return None


def extract_module_hint(text: str) -> str:
    m = re.search(r'File "([^"]+\.py)"', text)
    if m:
        return m.group(1)
    m = re.search(r'((?:ui|scripts|repo|portal_[^/\\]+)[/\\][^\s:]+\.py)', text)
    if m:
        return m.group(1)
    return ""


def incident_exists(conn: sqlite3.Connection, file_path: str, error_text: str) -> bool:
    cur = conn.cursor()
    cur.execute(
        """
        SELECT 1 FROM incident_logs
        WHERE file_path = ? AND error_text = ?
        ORDER BY id DESC LIMIT 1
        """,
        (file_path, error_text[:500]),
    )
    return cur.fetchone() is not None


def insert_incident(conn: sqlite3.Connection, source_file: Path, text: str, rule: ProblemRule) -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    incident_id = f"INC-AUTO-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    file_path = str(source_file.relative_to(ROOT)) if source_file.is_relative_to(ROOT) else str(source_file)
    module_hint = extract_module_hint(text)
    err_excerpt = text[:500]
    if incident_exists(conn, file_path, err_excerpt):
        cur = conn.cursor()
        cur.execute(
            "SELECT incident_id FROM incident_logs WHERE file_path=? AND error_text=? ORDER BY id DESC LIMIT 1",
            (file_path, err_excerpt),
        )
        row = cur.fetchone()
        return row[0] if row else ""
    conn.execute(
        """
        INSERT INTO incident_logs
        (incident_id, project_name, module_name, file_path, error_text, problem_code,
         trigger_context, impact_scope, resolved_solution_code, resolution_result, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            incident_id,
            "AI_dev_workbench",
            module_hint,
            file_path,
            err_excerpt,
            rule.problem_category,
            f"auto_observed_from:{source_file.name}",
            "workbench_or_target_project",
            "",
            rule.recommended_solution,
            now,
        ),
    )
    return incident_id


def improvement_exists(conn: sqlite3.Connection, title: str) -> bool:
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM workbench_self_improvements WHERE title=? ORDER BY id DESC LIMIT 1", (title,))
    return cur.fetchone() is not None


def insert_improvement(conn: sqlite3.Connection, incident_id: str, rule: ProblemRule) -> None:
    title = f"自动建议：{rule.title}"
    if improvement_exists(conn, title):
        return
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    code = f"WBI-AUTO-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    conn.execute(
        """
        INSERT INTO workbench_self_improvements
        (improvement_code, source_type, source_incident_id, title, description,
         improvement_type, target_file, status, expected_gain, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            code,
            "auto_observer",
            incident_id,
            title,
            rule.workbench_upgrade,
            "workflow",
            "ui/dev_console.py",
            "todo",
            "减少重复犯错，让工作台自动提示更好的处理路径。",
            now,
            now,
        ),
    )


def observe_once() -> dict:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    summary = {
        "scanned_files": [],
        "detected": [],
        "inserted_incidents": 0,
        "inserted_improvements": 0,
        "latest_summary": "",
    }
    with get_conn() as conn:
        ensure_min_tables(conn)
        files = latest_files(8)
        summary["scanned_files"] = [str(f.relative_to(ROOT)) if f.is_relative_to(ROOT) else str(f) for f in files]
        for path in files:
            text = read_text(path)
            if not text:
                continue
            rule = detect_rule(text)
            if not rule:
                continue
            incident_id = insert_incident(conn, path, text, rule)
            if incident_id:
                summary["inserted_incidents"] += 1
                insert_improvement(conn, incident_id, rule)
                summary["inserted_improvements"] += 1
                summary["detected"].append(
                    {
                        "source": str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
                        "problem_category": rule.problem_category,
                        "title": rule.title,
                        "recommended_solution": rule.recommended_solution,
                        "workbench_upgrade": rule.workbench_upgrade,
                    }
                )
        conn.commit()
    if summary["detected"]:
        first = summary["detected"][0]
        summary["latest_summary"] = (
            f"最近观察到问题：{first['title']}（{first['problem_category']}）。"
            f"建议：{first['recommended_solution']}"
        )
    else:
        summary["latest_summary"] = "最近未观察到新的典型问题。"
    return summary


if __name__ == "__main__":
    result = observe_once()
    output_path = Path("runtime/self_dev_last_report.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"Self-dev report saved to: {output_path}")
