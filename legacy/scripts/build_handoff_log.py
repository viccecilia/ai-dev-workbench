# -*- coding: utf-8 -*-
from __future__ import annotations

import argparse
import json
import sqlite3
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "docs"
REPORTS_DIR = ROOT / "reports"
RUNTIME_DIR = ROOT / "runtime"
DB_PATH = RUNTIME_DIR / "dev_console.db"
ROUND_STATE_PATH = RUNTIME_DIR / "round_state.json"


@dataclass
class RoundSummary:
    round_code: str
    phase_code: str
    goal: str
    status: str
    updated_files: list[str]
    changes: list[str]
    checks: list[str]
    conclusion: str
    next_steps: list[str]
    now_text: str


def ensure_dirs() -> None:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)


def read_round_state() -> dict[str, Any]:
    if ROUND_STATE_PATH.exists():
        try:
            return json.loads(ROUND_STATE_PATH.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def read_db_task_snapshot(limit: int = 8) -> list[dict[str, Any]]:
    if not DB_PATH.exists():
        return []
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute("""
            SELECT task_code, title, priority, status, related_files
            FROM dev_tasks
            ORDER BY updated_at DESC, created_at DESC
            LIMIT ?
        """, (limit,))
        rows = cur.fetchall()
        conn.close()
        return [dict(r) for r in rows]
    except Exception:
        return []


def parse_multiline_arg(value: str | None) -> list[str]:
    if not value:
        return []
    return [line.strip() for line in value.split("||") if line.strip()]


def build_plus_handoff(summary: RoundSummary, db_tasks: list[dict[str, Any]], round_state: dict[str, Any]) -> str:
    recent_task_lines = []
    for item in db_tasks:
        code = item.get("task_code", "")
        title = item.get("title", "")
        status = item.get("status", "")
        recent_task_lines.append(f"- {code} | {title} | status={status}")

    state_lines = []
    if round_state:
        for k, v in round_state.items():
            state_lines.append(f"- {k}: {v}")

    updated_files_block = "\n".join(f"- {x}" for x in summary.updated_files) or "- （暂无记录）"
    changes_block = "\n".join(f"- {x}" for x in summary.changes) or "- （暂无记录）"
    checks_block = "\n".join(f"- {x}" for x in summary.checks) or "- （暂无记录）"
    next_block = "\n".join(f"- {x}" for x in summary.next_steps) or "- （待补充）"
    db_tasks_block = "\n".join(recent_task_lines) or "- （数据库中暂未读取到最近任务）"
    state_block = "\n".join(state_lines) or "- （暂无 round_state.json）"

    return f"""# Planfome + AI Dev Workbench 交接说明（PLUS_HANDOFF）

## 1. 项目目的
Planfome 是一个面向日本接送机 / 包车 / 派车调度业务的多角色 SaaS 系统。  
目标是逐步打通：

```text
旅行社端 → 车公司端 → 司机端 → 平台端
```

当前开发模式不是完全自动开发，而是：

```text
Plus 指导
→ Workbench 执行
→ 自动检测
→ 人工复核
→ 再进入下一轮
```

---

## 2. 项目背景
本项目围绕以下业务场景：
- 接机
- 送机
- 包车
- 派车调度
- 旅行社发布订单
- 车公司查看 / 接单 / 派车
- 司机接收任务 / 回传执行状态
- 平台统一调度与审批

技术栈：
- Python
- Streamlit
- SQLite
- AI Dev Workbench
- ChatGPT Plus（指导层）

---

## 3. 当前开发模式
### Plus 负责
- 判断现状
- 拆任务
- 给目标
- 看检测结果
- 决定下一轮

### Workbench 负责
- 读取任务文件
- 入库
- 调用修复器
- 修改目标文件
- 自动备份
- 自动语法检查
- 自动 flow test
- 自动生成日志

### 人工负责
- 复核每轮结果
- 将 handoff 文件发给新的 Plus 窗口
- 决定是否继续推进

---

## 4. 当前轮次状态
- round_code: {summary.round_code}
- phase_code: {summary.phase_code}
- status: {summary.status}
- 更新时间: {summary.now_text}

### 当前轮目标
{summary.goal}

---

## 5. 当前轮修改文件
{updated_files_block}

---

## 6. 当前轮修改内容
{changes_block}

---

## 7. 当前轮检测结果
{checks_block}

---

## 8. 当前轮结论
{summary.conclusion}

---

## 9. 建议下一步
{next_block}

---

## 10. 数据库最近任务快照
{db_tasks_block}

---

## 11. 当前 round_state 快照
{state_block}

---

## 12. 当前项目重点
### A. 车公司端
车公司端基础需求和框架已基本写入代码，但还需要继续补：
- 任务日历
- 数据接入
- 任务详情
- 派车动作
- dispatch_assignments 联动
- flow test

### B. Workbench 当前定位
不是“全自动自己决定方向”，而是：
- Plus 指挥
- Workbench 执行
- 日志交接
- 人工验收

### C. 当前推荐方法
每轮只做一个小目标，例如：
- 修 phase 切换
- 打通 publish_to_pool
- 接通 carrier 日历真实数据
- 补 dispatch_assignments 派车动作
- 补 flow test

---

## 13. 给新 Plus 窗口的要求
收到本文件后，不需要重新从零问背景。  
应直接基于本文件内容，进入：

```text
读取现状
→ 拆下一轮任务
→ 指导 Workbench 执行
```
"""


def build_round_report(summary: RoundSummary) -> str:
    updated_files_block = "\n".join(f"- {x}" for x in summary.updated_files) or "- （暂无记录）"
    changes_block = "\n".join(f"- {x}" for x in summary.changes) or "- （暂无记录）"
    checks_block = "\n".join(f"- {x}" for x in summary.checks) or "- （暂无记录）"
    next_block = "\n".join(f"- {x}" for x in summary.next_steps) or "- （待补充）"

    return f"""# {summary.round_code} REPORT

## 本轮目标
{summary.goal}

## 阶段
- phase_code: {summary.phase_code}
- status: {summary.status}
- 更新时间: {summary.now_text}

## 修改文件
{updated_files_block}

## 修改摘要
{changes_block}

## 自动检测结果
{checks_block}

## 本轮结论
{summary.conclusion}

## 下一轮建议
{next_block}
"""


def append_progress_log(summary: RoundSummary) -> None:
    progress_path = DOCS_DIR / "PROJECT_PROGRESS_LOG.md"
    header = "# PROJECT_PROGRESS_LOG\n\n"
    if not progress_path.exists():
        progress_path.write_text(header, encoding="utf-8")

    entry = f"""## {summary.now_text} / {summary.round_code}
- 阶段：{summary.phase_code}
- 状态：{summary.status}
- 目标：{summary.goal}
- 修改文件：{", ".join(summary.updated_files) if summary.updated_files else "暂无"}
- 修改内容：{"；".join(summary.changes) if summary.changes else "暂无"}
- 检测结果：{"；".join(summary.checks) if summary.checks else "暂无"}
- 结论：{summary.conclusion}
- 下一步：{"；".join(summary.next_steps) if summary.next_steps else "待补充"}

"""
    with progress_path.open("a", encoding="utf-8") as f:
        f.write(entry)


def write_round_state(summary: RoundSummary) -> None:
    state = {
        "current_round": summary.round_code,
        "phase_code": summary.phase_code,
        "status": summary.status,
        "goal": summary.goal,
        "updated_files": summary.updated_files,
        "changes": summary.changes,
        "checks": summary.checks,
        "conclusion": summary.conclusion,
        "next_steps": summary.next_steps,
        "updated_at": summary.now_text,
    }
    ROUND_STATE_PATH.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--round-code", required=True, help="例如 ROUND-001")
    parser.add_argument("--phase-code", default="PHASE-UNKNOWN")
    parser.add_argument("--goal", required=True)
    parser.add_argument("--status", default="stopped_for_review")
    parser.add_argument("--updated-files", default="", help="用 || 分隔")
    parser.add_argument("--changes", default="", help="用 || 分隔")
    parser.add_argument("--checks", default="", help="用 || 分隔")
    parser.add_argument("--conclusion", default="本轮已完成，等待 Plus 复核。")
    parser.add_argument("--next-steps", default="", help="用 || 分隔")
    args = parser.parse_args()

    ensure_dirs()

    now_text = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    summary = RoundSummary(
        round_code=args.round_code,
        phase_code=args.phase_code,
        goal=args.goal,
        status=args.status,
        updated_files=parse_multiline_arg(args.updated_files),
        changes=parse_multiline_arg(args.changes),
        checks=parse_multiline_arg(args.checks),
        conclusion=args.conclusion,
        next_steps=parse_multiline_arg(args.next_steps),
        now_text=now_text,
    )

    db_tasks = read_db_task_snapshot()
    round_state = read_round_state()

    plus_handoff_path = DOCS_DIR / "PLUS_HANDOFF.md"
    plus_handoff_path.write_text(build_plus_handoff(summary, db_tasks, round_state), encoding="utf-8")

    round_report_path = REPORTS_DIR / f"{summary.round_code.lower().replace('-', '_')}_report.md"
    round_report_path.write_text(build_round_report(summary), encoding="utf-8")

    append_progress_log(summary)
    write_round_state(summary)

    print("====== HANDOFF LOG GENERATED ======")
    print(f"PLUS_HANDOFF: {plus_handoff_path}")
    print(f"ROUND_REPORT: {round_report_path}")
    print(f"PROGRESS_LOG: {DOCS_DIR / 'PROJECT_PROGRESS_LOG.md'}")
    print(f"ROUND_STATE: {ROUND_STATE_PATH}")


if __name__ == "__main__":
    main()
