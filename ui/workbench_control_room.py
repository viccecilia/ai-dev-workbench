# -*- coding: utf-8 -*-
from __future__ import annotations

import json
import html
import os
import re
import shutil
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

import streamlit as st

try:
    from scripts.project_context import get_project_context
    from scripts.codex_cli_adapter import codex_cli_path
except ModuleNotFoundError:
    sys.path.append(str(Path(__file__).resolve().parents[1] / "scripts"))
    from project_context import get_project_context
    from codex_cli_adapter import codex_cli_path


ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "runtime"
ITERATION_LOOP = RUNTIME / "iteration_loop"
UI_RUNNER_STATE = ITERATION_LOOP / "UI_RUNNER_STATE.json"
UI_ACTIVE_RUN = ITERATION_LOOP / "UI_ACTIVE_RUN.json"
UI_PENDING_ROUND = ITERATION_LOOP / "UI_PENDING_ROUND.json"
VERIFICATION = RUNTIME / "verification"
OBSERVER = RUNTIME / "observer"
RESULTS = RUNTIME / "results"
EXECUTION_ENGINE = RUNTIME / "execution_engine"
PROJECT_STATE = RUNTIME / "project_state"
DECISION = RUNTIME / "decision"
API_CONTEXT = RUNTIME / "api_context"
GOAL_STATE = RUNTIME / "goal_state"
EXECUTION_QUEUE = ROOT / "workbench_execution_queue" / "queue.json"
ROUND_QUEUE_RUNNER = ROOT / "scripts" / "round_queue_runner.py"
GOAL_PARSER = ROOT / "scripts" / "goal_parser.py"
ROUND_AUTO_GENERATOR = ROOT / "scripts" / "round_auto_generator.py"
ENGINE_CONFIG = ROOT / "config" / "execution_engine_config.json"
API_SMOKE_TEST = ROOT / "scripts" / "api_smoke_test.py"


def ui_runner_state_path() -> Path:
    return ITERATION_LOOP / "UI_RUNNER_STATE.json"


def ui_active_run_path() -> Path:
    return ITERATION_LOOP / "UI_ACTIVE_RUN.json"


def ui_pending_round_path() -> Path:
    return ITERATION_LOOP / "UI_PENDING_ROUND.json"

ENGINE_LABELS = {
    "openai_api": "ChatGPT / OpenAI API",
    "deepseek_api": "DeepSeek API",
    "codex": "Codex",
    "manual_chatgpt_plus": "Manual ChatGPT Plus",
}
ENGINE_BUTTONS = [
    ("openai_api", "使用 ChatGPT / OpenAI API"),
    ("deepseek_api", "使用 DeepSeek API"),
    ("codex", "使用 Codex"),
    ("manual_chatgpt_plus", "使用 Manual ChatGPT Plus"),
]

STATUS_COLORS = {
    "accepted": "#15803d",
    "completed": "#15803d",
    "passed": "#15803d",
    "pass": "#15803d",
    "success": "#15803d",
    "running": "#0369a1",
    "processing": "#0369a1",
    "ready": "#7c3aed",
    "pending": "#64748b",
    "blocked": "#ca8a04",
    "risk": "#ca8a04",
    "warning": "#ca8a04",
    "failed": "#b91c1c",
    "fail": "#b91c1c",
    "error": "#b91c1c",
    "skipped": "#64748b",
    "unknown": "#64748b",
}

STATUS_LABELS = {
    "accepted": "已验收",
    "completed": "已完成",
    "passed": "已通过",
    "pass": "通过",
    "success": "成功",
    "running": "执行中",
    "processing": "处理中",
    "ready": "就绪",
    "pending": "等待中",
    "blocked": "已阻断",
    "risk": "风险",
    "warning": "风险",
    "failed": "失败",
    "fail": "失败",
    "error": "错误",
    "skipped": "已跳过",
    "unknown": "未知",
}

STATUS_ICONS = {
    "accepted": "✔",
    "completed": "✔",
    "passed": "✔",
    "pass": "✔",
    "success": "✔",
    "failed": "❌",
    "fail": "❌",
    "error": "❌",
    "blocked": "⚠",
    "risk": "⚠",
    "warning": "⚠",
    "running": "🔄",
    "processing": "🔄",
}

ROUND_GROUP_LABELS = {
    "CODEX": "Codex 接入组",
    "API": "API 纠偏组",
    "UI": "控制台易用组",
    "SYS": "执行治理组",
    "AUTO": "自动推进组",
    "TEST": "验证测试组",
}

BLUEPRINT_PATH_BY_GROUP = {
    "CODEX": "执行治理阶段 → Codex 治理层 → 证据与边界控制",
    "API": "执行治理阶段 → API 纠偏层 → 判断建议接入",
    "UI": "产品化阶段 → 控制台易用层 → Dashboard 进度中心",
    "SYS": "执行治理阶段 → 调度与策略核心 → 自动推进闭环",
    "AUTO": "执行治理阶段 → 自动目标层 → 自迭代推进",
    "TEST": "验证阶段 → 安全测试层 → 闭环验收",
}

DEPLOYMENT_ROADMAP = [
    {
        "phase": "阶段1",
        "title": "本地运行",
        "status": "当前优先",
        "description": "继续以本机 runtime、queue、Control Room 为主，先保证执行闭环、证据链和回退能力稳定。",
    },
    {
        "phase": "阶段2",
        "title": "GitHub/Git 管理版本",
        "status": "下一步",
        "description": "通过本地 Git checkpoint 管理可回退节点，后续再接 GitHub 远程 push 与 PR 审核。",
    },
    {
        "phase": "阶段3",
        "title": "服务器部署",
        "status": "后置",
        "description": "等本地执行、验证、回退稳定后，再规划服务器运行目录、权限、日志和守护进程。",
    },
    {
        "phase": "阶段4",
        "title": "微信 / OpenClaw 指挥与回信",
        "status": "最后接入",
        "description": "只在服务器部署稳定后接入外部指挥入口；微信/OpenClaw 只发指令和收回信，不绕过 Workbench Gate。",
    },
]


def read_text_safe(path: Path, default: str = "", limit: int | None = None) -> str:
    if not path.exists():
        return default
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except Exception as exc:
        text = default or f"[read error] {path}: {exc}"
    if limit and len(text) > limit:
        return text[:limit] + "\n\n...[truncated]"
    return text


def read_json_safe(path: Path, default: dict[str, Any] | None = None) -> dict[str, Any]:
    fallback = default if default is not None else {}
    text = read_text_safe(path)
    if not text:
        return fallback
    try:
        data = json.loads(text)
    except Exception as exc:
        return {"_read_error": str(exc), "_path": str(path), "_raw": text[:1000]}
    return data if isinstance(data, dict) else {"value": data}


def write_json_safe(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def file_exists(path: Path) -> bool:
    return path.exists()


def mtime(path: Path) -> str:
    if not path.exists():
        return "-"
    return datetime.fromtimestamp(path.stat().st_mtime).isoformat(timespec="seconds")


def rel(path: Path | str) -> str:
    value = Path(path)
    try:
        return str(value.relative_to(ROOT))
    except ValueError:
        return str(value)


def load_project_selector_state() -> dict[str, Any]:
    try:
        workspace_context = get_project_context(prefer_legacy_self=False)
        legacy_context = get_project_context(prefer_legacy_self=True)
    except Exception as exc:
        return {
            "project_id": "workbench_self",
            "project_root": str(ROOT),
            "project_runtime": str(RUNTIME),
            "project_queue": str(EXECUTION_QUEUE),
            "workspace_mode": "legacy",
            "project_workspace_exists": False,
            "error": str(exc),
        }

    project_root = Path(workspace_context.get("project_root", ""))
    if project_root.exists():
        selected = workspace_context
        workspace_mode = "project_workspace"
    else:
        selected = legacy_context
        workspace_mode = "legacy"

    return {
        "project_id": selected.get("project_id", "workbench_self"),
        "project_root": selected.get("project_root", str(ROOT)),
        "project_runtime": selected.get("project_runtime", str(RUNTIME)),
        "project_queue": selected.get("project_queue", str(EXECUTION_QUEUE)),
        "workspace_mode": workspace_mode,
        "compatibility_mode": selected.get("compatibility_mode", workspace_mode),
        "project_workspace_exists": project_root.exists(),
        "error": "",
    }


def status_key(status: Any) -> str:
    return str(status or "unknown").strip().lower()


def status_badge(status: Any) -> str:
    raw = str(status or "unknown").strip()
    key = status_key(raw.split(" ", 1)[0])
    color = STATUS_COLORS.get(key, STATUS_COLORS["unknown"])
    suffix = raw.split(" ", 1)[1] if " " in raw else ""
    label = STATUS_LABELS.get(key, raw or STATUS_LABELS["unknown"])
    icon = STATUS_ICONS.get(key, "")
    display = f"{icon} {label} {suffix}".strip()
    return (
        f"<span class='status-pill' style='border-color:{color};"
        f"color:{color};background:{color}14'>{display}</span>"
    )


def status_label(status: Any) -> str:
    return STATUS_LABELS.get(status_key(status), str(status or STATUS_LABELS["unknown"]))


def round_group_key(round_id: str) -> str:
    match = re.match(r"^ROUND-([A-Z]+)", str(round_id or ""))
    return match.group(1) if match else "UNKNOWN"


def round_number(round_id: str) -> int:
    numbers = re.findall(r"(\d+)", str(round_id or ""))
    return int(numbers[-1]) if numbers else 0


def round_sort_key(round_id: str) -> tuple[str, int, str]:
    return (round_group_key(round_id), round_number(round_id), str(round_id))


def format_status_badge(status: str) -> str:
    return status_badge(status)


def inject_css() -> None:
    st.markdown(
        """
        <style>
        .block-container { padding-top: 24px; }
        .header-band {
          border: 1px solid #dbe3ef;
          border-radius: 8px;
          background: #f8fafc;
          padding: 18px 20px;
          margin-bottom: 18px;
        }
        .eyebrow {
          color: #64748b;
          font-size: 12px;
          font-weight: 700;
          letter-spacing: .08em;
          text-transform: uppercase;
        }
        .headline {
          color: #0f172a;
          font-size: 28px;
          font-weight: 750;
          margin-top: 4px;
        }
        .subtle { color: #475569; font-size: 14px; margin-top: 4px; }
        .section-title {
          color: #0f172a;
          font-size: 15px;
          font-weight: 750;
          margin: 10px 0 8px;
        }
        .status-pill {
          display: inline-block;
          border: 1px solid;
          border-radius: 999px;
          padding: 2px 9px;
          font-size: 12px;
          font-weight: 700;
          margin-right: 6px;
          line-height: 20px;
        }
        .summary-row {
          border: 1px solid #dbe3ef;
          border-radius: 8px;
          background: #ffffff;
          padding: 10px 12px;
          margin-bottom: 8px;
        }
        .summary-label { color:#64748b; font-size:12px; }
        .summary-value { color:#0f172a; font-size:14px; font-weight:650; overflow-wrap:anywhere; }
        .progress-card {
          border: 1px solid #dbe3ef;
          border-radius: 8px;
          background: #ffffff;
          padding: 12px 14px;
          min-height: 112px;
        }
        .progress-title {
          color:#64748b;
          font-size:12px;
          font-weight:700;
          margin-bottom:6px;
        }
        .progress-main {
          color:#0f172a;
          font-size:18px;
          font-weight:750;
          overflow-wrap:anywhere;
        }
        .progress-sub {
          color:#475569;
          font-size:12px;
          margin-top:6px;
          overflow-wrap:anywhere;
        }
        .flow-stepper {
          display:grid;
          grid-template-columns: repeat(10, minmax(76px, 1fr));
          gap: 6px;
          align-items: stretch;
          margin: 10px 0 12px;
          overflow-x: auto;
          padding-bottom: 2px;
        }
        .flow-step {
          border: 1px solid #dbe3ef;
          border-radius: 8px;
          background: #f8fafc;
          min-height: 72px;
          padding: 8px 8px 7px;
          position: relative;
        }
        .flow-step::after {
          content: "";
          position: absolute;
          top: 50%;
          right: -7px;
          width: 7px;
          height: 2px;
          background: #cbd5e1;
        }
        .flow-step:last-child::after { display:none; }
        .flow-dot {
          width: 10px;
          height: 10px;
          border-radius: 999px;
          margin-bottom: 6px;
          background: #94a3b8;
        }
        .flow-name {
          color: #0f172a;
          font-size: 12px;
          font-weight: 750;
          line-height: 1.25;
          overflow-wrap: anywhere;
        }
        .flow-status {
          color: #475569;
          font-size: 11px;
          margin-top: 5px;
          overflow-wrap: anywhere;
        }
        .flow-step.done { border-color:#bbf7d0; background:#f0fdf4; }
        .flow-step.done .flow-dot { background:#16a34a; }
        .flow-step.running { border-color:#bfdbfe; background:#eff6ff; }
        .flow-step.running .flow-dot { background:#2563eb; }
        .flow-step.failed { border-color:#fecaca; background:#fef2f2; }
        .flow-step.failed .flow-dot { background:#dc2626; }
        .flow-step.waiting { border-color:#e2e8f0; background:#f8fafc; }
        .flow-step.waiting .flow-dot { background:#94a3b8; }
        .flow-step.skipped { border-color:#e5e7eb; background:#f9fafb; }
        .flow-step.skipped .flow-dot { background:#9ca3af; }
        .flow-step.warning { border-color:#fde68a; background:#fffbeb; }
        .flow-step.warning .flow-dot { background:#d97706; }
        .lifecycle-banner {
          border: 1px solid #dbe3ef;
          border-radius: 8px;
          padding: 12px 14px;
          margin: 10px 0 12px;
          background: #f8fafc;
        }
        .lifecycle-banner.started { border-color:#bfdbfe; background:#eff6ff; }
        .lifecycle-banner.running { border-color:#bfdbfe; background:#eff6ff; }
        .lifecycle-banner.accepted { border-color:#bbf7d0; background:#f0fdf4; }
        .lifecycle-banner.failed { border-color:#fecaca; background:#fef2f2; }
        .lifecycle-banner.blocked { border-color:#fde68a; background:#fffbeb; }
        .lifecycle-title {
          color:#0f172a;
          font-size:16px;
          font-weight:800;
          margin-bottom:4px;
        }
        .lifecycle-detail {
          color:#475569;
          font-size:13px;
          overflow-wrap:anywhere;
        }
        .top-anchor-nav {
          position: sticky;
          top: 0;
          z-index: 20;
          display: flex;
          gap: 8px;
          flex-wrap: wrap;
          border: 1px solid #dbe3ef;
          border-radius: 8px;
          background: #ffffff;
          padding: 8px 10px;
          margin: 0 0 14px;
        }
        .top-anchor-nav a {
          color: #0f172a;
          text-decoration: none;
          border: 1px solid #dbe3ef;
          border-radius: 999px;
          padding: 4px 10px;
          font-size: 13px;
          font-weight: 700;
          background: #f8fafc;
        }
        .top-anchor-nav a:hover {
          border-color: #94a3b8;
          background: #eef2ff;
        }
        .anchor-target {
          display: block;
          position: relative;
          top: -72px;
          visibility: hidden;
        }
        .focus-card {
          border: 1px solid #dbe3ef;
          border-radius: 8px;
          background: #ffffff;
          padding: 14px 16px;
          margin-bottom: 10px;
        }
        .focus-label {
          color:#64748b;
          font-size:12px;
          font-weight:750;
          margin-bottom:6px;
        }
        .focus-value {
          color:#0f172a;
          font-size:18px;
          font-weight:750;
          overflow-wrap:anywhere;
        }
        .status-legend {
          color:#475569;
          font-size:13px;
          margin: 6px 0 14px;
        }
        .pipeline-step {
          border: 1px solid #dbe3ef;
          border-left: 4px solid #64748b;
          border-radius: 8px;
          padding: 12px;
          margin-bottom: 10px;
          background: #fff;
        }
        .pipeline-step.success, .pipeline-step.passed, .pipeline-step.accepted {
          border-left-color: #15803d;
          background: #f0fdf4;
        }
        .pipeline-step.running {
          border-left-color: #0369a1;
          background: #eff6ff;
        }
        .pipeline-step.failed, .pipeline-step.blocked {
          border-left-color: #b91c1c;
          background: #fef2f2;
        }
        .small-note { color:#64748b; font-size:12px; }
        div[data-testid="stMetric"] {
          background: #ffffff;
          border: 1px solid #dbe3ef;
          border-radius: 8px;
          padding: 10px 12px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def load_queue() -> dict[str, Any]:
    return read_json_safe(EXECUTION_QUEUE, default={"rounds": []})


def load_project_overview() -> dict[str, Any]:
    progress_path = PROJECT_STATE / "PROJECT_PROGRESS.json"
    blueprint_path = PROJECT_STATE / "PROJECT_BLUEPRINT_STATUS.md"
    progress = read_json_safe(progress_path, default={})
    blueprint_text = read_text_safe(blueprint_path, default="")
    completed = progress.get("completed_capabilities") if isinstance(progress.get("completed_capabilities"), list) else []
    latest_round = progress.get("latest_round") if isinstance(progress.get("latest_round"), dict) else {}
    return {
        "progress_exists": progress_path.exists(),
        "blueprint_exists": blueprint_path.exists(),
        "phase": progress.get("current_phase", "unknown"),
        "phase_confidence": progress.get("current_phase_confidence", "unknown"),
        "strategy": progress.get("current_strategy", "unknown"),
        "strategy_round_type": progress.get("current_strategy_round_type", ""),
        "focus": progress.get("current_focus", "尚未记录项目重点"),
        "completed_capabilities": completed,
        "total_rounds": progress.get("total_rounds", 0),
        "accepted_rounds": progress.get("accepted_rounds", 0),
        "failed_rounds": progress.get("failed_rounds", 0),
        "blocked_rounds": progress.get("blocked_rounds", 0),
        "ready_rounds": progress.get("ready_rounds", 0),
        "latest_round": latest_round,
        "round_summaries_count": progress.get("round_summaries_count", 0),
        "generated_at": progress.get("generated_at", "-"),
        "blueprint_text": blueprint_text,
    }


def queue_index() -> dict[str, dict[str, Any]]:
    index: dict[str, dict[str, Any]] = {}
    for item in queue_items():
        round_id = round_id_of(item)
        if round_id:
            index[round_id] = item
    return index


def parse_summary_field(text: str, label: str) -> str:
    prefix = f"{label}:"
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith(prefix):
            return stripped.split(":", 1)[1].strip().strip("`")
    return ""


def first_changed_file(summary_text: str) -> str:
    in_changed = False
    for line in summary_text.splitlines():
        stripped = line.strip()
        if stripped == "## What Changed":
            in_changed = True
            continue
        if in_changed and stripped.startswith("## "):
            return ""
        if in_changed and stripped.startswith("- "):
            return stripped[2:].strip()
    return ""


def gate_status_from_summary(summary_text: str) -> str:
    for line in summary_text.splitlines():
        stripped = line.strip()
        if stripped.startswith("- gate_status:"):
            return stripped.split(":", 1)[1].strip().strip("`")
    return ""


def action_package_for_round(round_id: str, queue_item: dict[str, Any]) -> dict[str, Any]:
    package_path = queue_item.get("action_package_path")
    if package_path:
        return read_json_safe(ROOT / str(package_path), default={})
    round_path = queue_item.get("path")
    if round_path:
        return read_json_safe(ROOT / str(round_path) / "ACTION_PACKAGE.json", default={})
    return read_json_safe(ROOT / "workbench_execution_queue" / round_id / "ACTION_PACKAGE.json", default={})


def build_evolution_timeline(limit: int = 18) -> list[dict[str, Any]]:
    summaries = sorted(RESULTS.glob("ROUND-*/ROUND_SUMMARY.md"), key=lambda path: path.stat().st_mtime)
    index = queue_index()
    events: list[dict[str, Any]] = []
    for summary_path in summaries:
        round_id = summary_path.parent.name
        summary_text = read_text_safe(summary_path, default="")
        queue_item = index.get(round_id, {})
        action_package = action_package_for_round(round_id, queue_item)
        status = queue_item.get("status") or ("accepted" if gate_status_from_summary(summary_text) == "pass" else "unknown")
        changed = first_changed_file(summary_text)
        strategy = action_package.get("strategy") or queue_item.get("strategy") or queue_item.get("execution_mode") or "unknown"
        actions = action_package.get("actions") if isinstance(action_package.get("actions"), list) else []
        action_type = actions[0].get("action_type") if actions and isinstance(actions[0], dict) else ""
        description = changed or parse_summary_field(summary_text, "Round") or "暂无总结详情"
        events.append(
            {
                "round_id": round_id,
                "generated_at": parse_summary_field(summary_text, "Generated At") or mtime(summary_path),
                "strategy": strategy,
                "action_type": action_type,
                "status": status,
                "result": "accepted" if status_key(status) in {"accepted", "completed"} else status,
                "description": description,
                "summary_path": rel(summary_path),
            }
        )
    return events[-limit:]


def build_decision_panel_state() -> dict[str, Any]:
    strategy_path = PROJECT_STATE / "ROUND_STRATEGY.json"
    optimization_path = PROJECT_STATE / "STRATEGY_OPTIMIZATION.json"
    decision_path = DECISION / "DECISION_RESULT.json"
    fallback_decision_path = PROJECT_STATE / "DECISION_RESULT.json"
    strategy = read_json_safe(strategy_path, default={})
    optimization = read_json_safe(optimization_path, default={})
    decision = read_json_safe(decision_path, default={})
    if not decision and fallback_decision_path.exists():
        decision = read_json_safe(fallback_decision_path, default={})

    current_strategy = str(strategy.get("strategy") or "unknown")
    phase = str(strategy.get("phase") or "unknown")
    strategy_reason = str(strategy.get("reason") or "")
    strategy_optimization = strategy.get("strategy_optimization") if isinstance(strategy.get("strategy_optimization"), dict) else {}
    optimization_policy = optimization.get("policy_adjustments") if isinstance(optimization.get("policy_adjustments"), dict) else {}
    optimization_action = str(optimization.get("action") or strategy_optimization.get("action", ""))
    optimization_reason = str(optimization.get("reason") or strategy_optimization.get("reason", ""))
    new_strategy = str(optimization.get("new_strategy") or optimization_policy.get("new_strategy", ""))
    source = "phase"
    if decision:
        source = "decision"
    if optimization_action:
        source = "optimization"
    previous_strategy = "polish" if optimization_action in {"redirect_execution", "reduce_polish_rounds"} else ""
    strategy_shift = bool(previous_strategy and current_strategy and previous_strategy != current_strategy)
    return {
        "current_strategy": current_strategy,
        "next_round_type": strategy.get("next_round_type", "unknown"),
        "phase": phase,
        "source": source,
        "reason": strategy_reason or optimization_reason or str(decision.get("reason", "")),
        "optimization_action": optimization_action,
        "optimization_reason": optimization_reason,
        "new_strategy": new_strategy,
        "previous_strategy": previous_strategy,
        "strategy_shift": strategy_shift,
        "decision": decision,
        "strategy": strategy,
        "optimization": optimization,
        "paths": {
            "strategy": rel(strategy_path),
            "optimization": rel(optimization_path),
            "decision": rel(decision_path if decision_path.exists() else fallback_decision_path),
        },
    }


def build_performance_panel_state() -> dict[str, Any]:
    performance_path = PROJECT_STATE / "PERFORMANCE_REPORT.json"
    optimization_path = PROJECT_STATE / "STRATEGY_OPTIMIZATION.json"
    strategy_path = PROJECT_STATE / "ROUND_STRATEGY.json"
    performance = read_json_safe(performance_path, default={})
    optimization = read_json_safe(optimization_path, default={})
    strategy = read_json_safe(strategy_path, default={})
    metrics = performance.get("metrics") if isinstance(performance.get("metrics"), dict) else {}
    summary = performance.get("summary") if isinstance(performance.get("summary"), dict) else {}
    recommendations = performance.get("recommendations") if isinstance(performance.get("recommendations"), list) else []
    optimization_action = str(optimization.get("action") or "")
    current_strategy = str(strategy.get("strategy") or "")
    new_strategy = str(optimization.get("new_strategy") or "")
    optimization_applied = bool(
        optimization_action
        and (
            current_strategy == new_strategy
            or (optimization_action == "redirect_execution" and current_strategy in {"expansion_safe", "safe_expansion"})
        )
    )
    return {
        "performance_exists": performance_path.exists(),
        "repeated_round_ratio": metrics.get("repeated_round_ratio", 0),
        "low_value_round_ratio": metrics.get("low_value_round_ratio", 0),
        "repeated_rounds_count": metrics.get("repeated_rounds_count", 0),
        "low_value_rounds_count": metrics.get("low_value_rounds_count", 0),
        "analyzed_result_rounds": metrics.get("analyzed_result_rounds", 0),
        "efficiency_needs_attention": bool(summary.get("efficiency_needs_attention")),
        "optimization_action": optimization_action or "none",
        "optimization_reason": optimization.get("reason", ""),
        "new_strategy": new_strategy,
        "current_strategy": current_strategy or "unknown",
        "optimization_applied": optimization_applied,
        "recommendations": recommendations,
        "paths": {
            "performance": rel(performance_path),
            "optimization": rel(optimization_path),
            "strategy": rel(strategy_path),
        },
    }


def latest_api_decision_log_entry() -> dict[str, Any]:
    log = read_json_safe(API_CONTEXT / "API_DECISION_LOG.json", default={})
    entries = log.get("entries") if isinstance(log.get("entries"), list) else []
    if entries and isinstance(entries[-1], dict):
        return entries[-1]
    if isinstance(log.get("value"), list) and log["value"] and isinstance(log["value"][-1], dict):
        return log["value"][-1]
    return {}


def list_text(value: Any) -> str:
    if isinstance(value, list):
        return "、".join(str(item) for item in value) if value else "-"
    return str(value or "-")


def first_available_reason(*items: Any) -> str:
    for item in items:
        if isinstance(item, str) and item.strip():
            return item.strip()
        if isinstance(item, list) and item:
            return "；".join(str(value) for value in item if str(value).strip())
        if isinstance(item, dict) and item:
            errors = item.get("errors") or item.get("reasons")
            if errors:
                return list_text(errors)
    return "-"


def build_issue_process_state(state: dict[str, Any]) -> dict[str, Any]:
    verification = state.get("verification") if isinstance(state.get("verification"), dict) else {}
    gate = state.get("gate") if isinstance(state.get("gate"), dict) else {}
    auto = state.get("auto") if isinstance(state.get("auto"), dict) else {}
    execution_result = state.get("execution_result") if isinstance(state.get("execution_result"), dict) else {}
    api_judgment = read_json_safe(API_CONTEXT / "API_JUDGMENT_RESULT.json", default={})
    api_log_entry = latest_api_decision_log_entry()

    current_error = first_available_reason(
        gate.get("reason"),
        gate.get("errors"),
        verification.get("reason"),
        verification.get("reasons"),
        verification.get("errors"),
        execution_result.get("error"),
        auto.get("reason"),
    )
    if current_error == "-" and status_key(state.get("gate_status")) in {"pass", "success"}:
        current_error = "当前没有活动报错。"

    gate_failure_reason = first_available_reason(
        gate.get("reason"),
        gate.get("failure_reason"),
        gate.get("errors"),
        gate.get("next_allowed_action"),
    )
    api_decision = str(api_judgment.get("decision") or api_log_entry.get("decision") or "未提供")
    api_reason = str(api_judgment.get("reason") or api_log_entry.get("reason") or "暂无 API 判断。")
    api_recommended = str(
        api_judgment.get("recommended_next_action")
        or api_log_entry.get("recommended_next_action")
        or "-"
    )
    applied_action = str(
        api_log_entry.get("applied_action")
        or gate.get("next_allowed_action")
        or state.get("next_allowed_action")
        or "-"
    )
    needs_human = any(
        token in str(value).lower()
        for value in [gate.get("next_allowed_action"), state.get("next_allowed_action"), applied_action, api_decision]
        for token in ["human", "manual", "request_human"]
    )
    if status_key(state.get("queue_status")) == "blocked" and api_decision in {"未提供", "stop"}:
        needs_human = True

    return {
        "current_error": current_error,
        "gate_failure_reason": gate_failure_reason,
        "api_decision": api_decision,
        "api_reason": api_reason,
        "api_confidence": api_judgment.get("confidence", api_log_entry.get("confidence", "-")),
        "api_risk_level": api_judgment.get("risk_level", api_log_entry.get("risk_level", "-")),
        "api_recommended": api_recommended,
        "required_files": list_text(api_judgment.get("required_files", [])),
        "forbidden_actions": list_text(api_judgment.get("forbidden_actions", [])),
        "applied_action": applied_action,
        "needs_human": needs_human,
        "gate_status": state.get("gate_status", "unknown"),
        "verification_status": state.get("verification_status", "unknown"),
        "queue_status": state.get("queue_status", "unknown"),
        "api_source": rel(API_CONTEXT / "API_JUDGMENT_RESULT.json"),
        "api_log": rel(API_CONTEXT / "API_DECISION_LOG.json"),
    }


def read_engine_config(path: str | Path = ENGINE_CONFIG) -> dict[str, Any]:
    config = read_json_safe(Path(path), default={})
    return config if isinstance(config, dict) else {}


def active_engine(config: dict[str, Any] | None = None) -> str:
    config = config if isinstance(config, dict) else read_engine_config()
    engine = str(config.get("active_engine") or "").strip()
    engines = config.get("engines") if isinstance(config.get("engines"), dict) else {}
    if engine and engine in engines:
        return engine
    return "manual_chatgpt_plus"


def available_engines(config: dict[str, Any] | None = None) -> list[str]:
    config = config if isinstance(config, dict) else read_engine_config()
    engines = config.get("engines") if isinstance(config.get("engines"), dict) else {}
    preferred = ["openai_api", "deepseek_api", "codex", "manual_chatgpt_plus"]
    ordered = [engine for engine in preferred if engine in engines]
    ordered.extend(engine for engine in engines if engine not in ordered)
    return ordered


def env_key_status(name: str) -> str:
    return "存在" if os.environ.get(name) else "缺失"


def write_active_engine(engine: str, path: str | Path = ENGINE_CONFIG) -> dict[str, Any]:
    path = Path(path)
    config = read_engine_config(path)
    engines = config.get("engines") if isinstance(config.get("engines"), dict) else {}
    if engine not in engines:
        return {"succeeded": False, "error": f"unknown engine: {engine}", "path": str(path)}
    config["active_engine"] = engine
    path.write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"succeeded": True, "active_engine": engine, "path": str(path)}


def engine_connectivity_status(engine: str) -> dict[str, Any]:
    if engine == "openai_api":
        ok = bool(os.environ.get("OPENAI_API_KEY"))
        return {"engine": engine, "available": ok, "status": "可用" if ok else "blocked", "detail": "OPENAI_API_KEY 存在" if ok else "OPENAI_API_KEY 缺失"}
    if engine == "deepseek_api":
        ok = bool(os.environ.get("DEEPSEEK_API_KEY"))
        return {"engine": engine, "available": ok, "status": "可用" if ok else "blocked", "detail": "DEEPSEEK_API_KEY 存在" if ok else "DEEPSEEK_API_KEY 缺失"}
    if engine == "codex":
        command = codex_cli_path("codex")
        return {"engine": engine, "available": bool(command), "status": "可用" if command else "blocked", "detail": command or "codex CLI 未在 PATH 中发现"}
    if engine == "manual_chatgpt_plus":
        return {"engine": engine, "available": True, "status": "人工模式", "detail": "人工 ChatGPT Plus 模式，无需连接测试，不会调用 API"}
    return {"engine": engine, "available": False, "status": "blocked", "detail": "未知执行器"}


def api_smoke_test_command(engine: str) -> list[str]:
    return [sys.executable, str(API_SMOKE_TEST), "--engine", engine]


def run_api_smoke_test(engine: str, timeout: int = 45) -> dict[str, Any]:
    if engine not in {"openai_api", "deepseek_api"}:
        return {
            "succeeded": False,
            "returncode": 1,
            "stdout": "",
            "stderr": "",
            "result": {
                "engine": engine,
                "status": "blocked",
                "error_type": "unsupported_engine",
                "message": "API smoke test only supports openai_api and deepseek_api.",
            },
        }
    completed = subprocess.run(
        api_smoke_test_command(engine),
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )
    try:
        parsed = json.loads(completed.stdout) if completed.stdout else {}
    except json.JSONDecodeError:
        parsed = {
            "engine": engine,
            "status": "error",
            "error_type": "invalid_response",
            "message": "api_smoke_test.py did not return valid JSON.",
        }
    return {
        "succeeded": completed.returncode == 0 and parsed.get("status") == "ok",
        "returncode": completed.returncode,
        "stdout": completed.stdout,
        "stderr": completed.stderr,
        "result": parsed,
    }


def runner_command(action: str, engine: str | None = None, round_id: str = "") -> list[str]:
    base = [sys.executable, str(ROUND_QUEUE_RUNNER)]
    selected_engine = engine or active_engine()
    target_args = ["--round-id", round_id] if round_id else []
    if action == "run_next":
        return base + ["--once", "--mode", "execute", "--engine", selected_engine, "--clear-control"] + target_args
    if action == "run_auto_loop":
        max_rounds = "1" if round_id else "5"
        return base + ["--auto-loop", "--max-rounds", max_rounds, "--mode", "execute", "--engine", selected_engine, "--clear-control"] + target_args
    if action == "pause":
        return base + ["--control", "pause"]
    if action == "stop":
        return base + ["--control", "stop"]
    raise ValueError(f"unsupported control action: {action}")


def runner_environment(engine: str | None = None) -> dict[str, str]:
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    selected_engine = engine or active_engine()
    if selected_engine == "codex":
        resolved = codex_cli_path("codex")
        if resolved:
            env["CODEX_CLI_PATH"] = resolved
    return env


def process_is_alive(pid: Any) -> bool:
    try:
        value = int(pid)
    except (TypeError, ValueError):
        return False
    if value <= 0:
        return False
    if os.name == "nt":
        try:
            completed = subprocess.run(
                ["tasklist", "/FI", f"PID eq {value}", "/FO", "CSV", "/NH"],
                cwd=str(ROOT),
                capture_output=True,
                text=True,
                timeout=5,
                check=False,
            )
        except Exception:
            return False
        output = (completed.stdout or "").strip().lower()
        return completed.returncode == 0 and str(value) in output and "no tasks" not in output
    try:
        os.kill(value, 0)
    except OSError:
        return False
    return True


def refresh_ui_runner_state(path: Path | None = None) -> dict[str, Any]:
    path = path or ui_runner_state_path()
    state = read_json_safe(path, default={})
    if not state:
        return {"status": "idle", "live": False}
    if state.get("status") == "running":
        live = process_is_alive(state.get("pid"))
        if live:
            state["live"] = True
            return state
        state = {
            **state,
            "status": "exited",
            "live": False,
            "finished_at": datetime.now().isoformat(timespec="seconds"),
            "note": "runner process is no longer alive; queue may still contain stale running status",
        }
        write_json_safe(path, state)
    else:
        state["live"] = False
    return state


def _legacy_trigger_runner_unused(action: str, timeout: int = 180) -> dict[str, Any]:
    selected_engine = active_engine()
    command = runner_command(action, engine=selected_engine)
    if action == "run_auto_loop":
        stdout_path = ITERATION_LOOP / "UI_RUNNER_STDOUT.log"
        stderr_path = ITERATION_LOOP / "UI_RUNNER_STDERR.log"
        ITERATION_LOOP.mkdir(parents=True, exist_ok=True)
        with stdout_path.open("w", encoding="utf-8") as stdout_file, stderr_path.open("w", encoding="utf-8") as stderr_file:
            process = subprocess.Popen(
                command,
                cwd=str(ROOT),
                stdout=stdout_file,
                stderr=stderr_file,
                text=True,
                env=runner_environment(selected_engine),
            )
        return {
            "action": action,
            "command": command,
            "returncode": None,
            "stdout": f"runner 已在后台启动，pid={process.pid}。输出日志：{stdout_path}",
            "stderr": "",
            "succeeded": True,
            "background": True,
            "pid": process.pid,
            "stdout_log": str(stdout_path),
            "stderr_log": str(stderr_path),
        }
    try:
        completed = subprocess.run(
            command,
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
            env=runner_environment(selected_engine),
        )
    except subprocess.TimeoutExpired as exc:
        return {
            "action": action,
            "command": command,
            "returncode": None,
            "stdout": exc.stdout or "",
            "stderr": f"runner 超过 {timeout} 秒仍未返回；未判定为业务失败。请查看 runtime/iteration_loop/ 或点击刷新。",
            "succeeded": False,
            "timed_out": True,
        }
    return {
        "action": action,
        "command": command,
        "returncode": completed.returncode,
        "stdout": completed.stdout,
        "stderr": completed.stderr,
        "succeeded": completed.returncode == 0,
    }


def trigger_runner(action: str, timeout: int = 180) -> dict[str, Any]:
    selected_engine = active_engine()
    target_round_id = next_ready_round_id()
    command = runner_command(action, engine=selected_engine, round_id=target_round_id)
    active_run: dict[str, Any] = {}
    cleared: list[str] = []
    if action == "run_auto_loop":
        existing = refresh_ui_runner_state()
        if existing.get("status") == "running" and existing.get("live"):
            return {
                "action": action,
                "command": command,
                "returncode": None,
                "stdout": "",
                "stderr": f"runner is already running, pid={existing.get('pid')}",
                "succeeded": False,
                "blocked": True,
                "pid": existing.get("pid"),
                "active_run": active_run,
                "cleared_residue": cleared,
            }
        cleared = clear_ui_run_residue(target_round_id)
        active_run = start_ui_active_run(action, selected_engine, target_round_id)
        if target_round_id:
            pending = load_ui_pending_round()
            if str(pending.get("round_id") or "") == target_round_id:
                pending["status"] = "started"
                pending["started_at"] = active_run.get("started_at", "")
                write_json_safe(ui_pending_round_path(), pending)
        stdout_path = ITERATION_LOOP / "UI_RUNNER_STDOUT.log"
        stderr_path = ITERATION_LOOP / "UI_RUNNER_STDERR.log"
        ITERATION_LOOP.mkdir(parents=True, exist_ok=True)
        with stdout_path.open("w", encoding="utf-8") as stdout_file, stderr_path.open("w", encoding="utf-8") as stderr_file:
            process = subprocess.Popen(
                command,
                cwd=str(ROOT),
                stdout=stdout_file,
                stderr=stderr_file,
                text=True,
                env=runner_environment(selected_engine),
            )
        write_json_safe(
            ui_runner_state_path(),
            {
                "status": "running",
                "live": True,
                "pid": process.pid,
                "action": action,
                "engine": selected_engine,
                "command": command,
                "stdout_log": str(stdout_path),
                "stderr_log": str(stderr_path),
                "started_at": datetime.now().isoformat(timespec="seconds"),
                "active_run_id": active_run.get("run_id", ""),
                "round_id": target_round_id,
                "cleared_residue": cleared,
            },
        )
        return {
            "action": action,
            "command": command,
            "returncode": None,
            "stdout": f"runner 已在后台启动，pid={process.pid}。输出日志：{stdout_path}",
            "stderr": "",
            "succeeded": True,
            "background": True,
            "pid": process.pid,
            "stdout_log": str(stdout_path),
            "stderr_log": str(stderr_path),
            "active_run": active_run,
            "cleared_residue": cleared,
        }
    if action == "run_next":
        cleared = clear_ui_run_residue(target_round_id)
        active_run = start_ui_active_run(action, selected_engine, target_round_id)
        if target_round_id:
            pending = load_ui_pending_round()
            if str(pending.get("round_id") or "") == target_round_id:
                pending["status"] = "started"
                pending["started_at"] = active_run.get("started_at", "")
                write_json_safe(ui_pending_round_path(), pending)
    try:
        completed = subprocess.run(
            command,
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
            env=runner_environment(selected_engine),
        )
    except subprocess.TimeoutExpired as exc:
        return {
            "action": action,
            "command": command,
            "returncode": None,
            "stdout": exc.stdout or "",
            "stderr": f"runner 超过 {timeout} 秒仍未返回；未判定为业务失败。请查看 runtime/iteration_loop/ 或点击刷新。",
            "succeeded": False,
            "timed_out": True,
            "active_run": active_run,
            "cleared_residue": cleared,
        }
    result = {
        "action": action,
        "command": command,
        "returncode": completed.returncode,
        "stdout": completed.stdout,
        "stderr": completed.stderr,
        "succeeded": completed.returncode == 0,
        "active_run": active_run,
        "cleared_residue": cleared,
    }
    return result


def render_engine_selector_panel() -> None:
    config = read_engine_config()
    selected = active_engine(config)
    engines = available_engines(config)

    st.markdown('<div class="section-title">执行器选择</div>', unsafe_allow_html=True)
    with st.expander("ChatGPT / DeepSeek / Codex 执行器", expanded=True):
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("当前执行器", ENGINE_LABELS.get(selected, selected))
        c2.metric("OpenAI Key", env_key_status("OPENAI_API_KEY"))
        c3.metric("DeepSeek Key", env_key_status("DEEPSEEK_API_KEY"))
        c4.metric("可用执行器", str(len(engines)))

        st.caption("这里只显示 API Key 是否存在，不显示 Key 内容。切换执行器只更新 active_engine，不写入 API Key。")
        st.write("可用 engines：`" + "`, `".join(engines) + "`")

        cols = st.columns(5)
        for index, (engine, label) in enumerate(ENGINE_BUTTONS):
            disabled = engine not in engines
            if cols[index].button(label, disabled=disabled, use_container_width=True, key=f"engine_select_{engine}"):
                result = write_active_engine(engine)
                if result["succeeded"]:
                    st.success(f"已切换到：{ENGINE_LABELS.get(engine, engine)}")
                    st.rerun()
                else:
                    st.error(result["error"])

        if cols[4].button("断开 API / 切回 Manual", use_container_width=True, key="engine_disconnect_manual"):
            result = write_active_engine("manual_chatgpt_plus")
            if result["succeeded"]:
                st.success("已切回 Manual ChatGPT Plus。当前不会调用 OpenAI / DeepSeek API。")
                st.rerun()
            else:
                st.error(result["error"])

        test_result = engine_connectivity_status(selected)
        if st.button("测试当前执行器连接", use_container_width=True, key="engine_connectivity_check"):
            if test_result["available"]:
                st.success(f"{test_result['status']}：{test_result['detail']}")
            else:
                st.warning(f"{test_result['status']}：{test_result['detail']}")

        if selected == "manual_chatgpt_plus":
            st.info("当前为人工 ChatGPT Plus 模式，不会调用 API。")
        elif selected in {"openai_api", "deepseek_api"}:
            st.warning("当前选择 API 执行器。连接测试只检查环境变量，不发真实大模型请求。")
            if st.button("测试当前执行器 API", use_container_width=True, key="engine_api_smoke_test"):
                with st.spinner("正在执行最小 API smoke test，不传业务上下文..."):
                    smoke = run_api_smoke_test(selected)
                payload = smoke["result"]
                if smoke["succeeded"]:
                    st.success(f"API 返回成功：{payload.get('response_text', '')}")
                else:
                    st.error(f"API 测试失败：{payload.get('error_type', 'unknown')} - {payload.get('message', '')}")
                st.caption(f"latency_ms: {payload.get('latency_ms', '-')}")
                with st.expander("API smoke test 输出", expanded=not smoke["succeeded"]):
                    st.json(payload)
                    if smoke.get("stderr"):
                        st.code(smoke["stderr"], language="text")
        elif selected == "codex":
            st.info("当前选择 Codex 执行器。连接测试只检查 codex CLI 是否可发现。")


def run_workbench_script(args: list[str], timeout: int = 120) -> dict[str, Any]:
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    completed = subprocess.run(
        [sys.executable] + args,
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
        env=env,
    )
    return {
        "command": [sys.executable] + args,
        "returncode": completed.returncode,
        "stdout": completed.stdout,
        "stderr": completed.stderr,
        "succeeded": completed.returncode == 0,
    }


def next_ui_goal_suffix() -> str:
    return datetime.now().strftime("%Y%m%d%H%M%S")


def clean_goal_name(task_text: str) -> str:
    first_line = next((line.strip() for line in task_text.splitlines() if line.strip()), "User submitted task")
    return first_line[:80]


def candidate_paths_from_task_text(task_text: str) -> list[str]:
    normalized = task_text.replace("\\", "/")
    patterns = [
        r"runtime/test_creation/[A-Za-z0-9_./-]+\.[A-Za-z0-9_-]+",
        r"sandbox_projects/[A-Za-z0-9_./-]+\.[A-Za-z0-9_-]+",
    ]
    candidates: list[str] = []
    for pattern in patterns:
        for match in re.finditer(pattern, normalized):
            candidate = match.group(0).strip("`'\"，。；,;:)")
            if candidate not in candidates:
                candidates.append(candidate)
    sandbox_dir_match = re.search(r"sandbox_projects/[A-Za-z0-9_./-]+/", normalized)
    if sandbox_dir_match:
        sandbox_dir = sandbox_dir_match.group(0).strip("`'\"，。；,;:)")
        if not re.search(r"\.[A-Za-z0-9_-]+/?$", sandbox_dir):
            file_names = re.findall(r"(?<![A-Za-z0-9_./-])([A-Za-z0-9_-]+\.(?:html|css|md|js|json|txt))(?![A-Za-z0-9_./-])", normalized, flags=re.IGNORECASE)
            for name in file_names:
                candidate = f"{sandbox_dir}{name}"
                if candidate not in candidates:
                    candidates.append(candidate)
    return candidates


def target_path_from_task_text(task_text: str, suffix: str) -> str:
    candidates = candidate_paths_from_task_text(task_text)
    if candidates:
        return candidates[0]
    normalized = task_text.replace("\\", "/")
    filename_match = re.search(r"(?<![A-Za-z0-9_.-])([A-Za-z0-9_.-]+\.txt)(?![A-Za-z0-9_.-])", normalized)
    if filename_match:
        return f"runtime/test_creation/{filename_match.group(1)}"
    return f"runtime/test_creation/ui_task_{suffix}.txt"


def target_scope_from_target_path(target_path: str) -> str:
    normalized = target_path.replace("\\", "/")
    if normalized.startswith("runtime/test_creation/"):
        return "runtime/test_creation/"
    if normalized.startswith("sandbox_projects/"):
        parts = normalized.split("/")
        if len(parts) >= 3:
            return "/".join(parts[:2]) + "/"
        return "sandbox_projects/"
    parent = normalized.rsplit("/", 1)[0] if "/" in normalized else "runtime/test_creation"
    return f"{parent}/"


def build_next_goal_text(task_text: str, suffix: str | None = None) -> str:
    suffix = suffix or next_ui_goal_suffix()
    goal_id = f"GOAL-UI-{suffix}"
    target_path = target_path_from_task_text(task_text, suffix)
    target_scope = target_scope_from_target_path(target_path)
    goal_name = clean_goal_name(task_text)
    return f"""Goal ID: {goal_id}
Goal Name: {goal_name}
Goal Type: local_action
Target Scope: {target_scope}
Allowed Actions:
- write_file
Forbidden Scope:
- scripts/
- ui/
- runtime/kernel/
- *.db
Expected Output:
- {target_path}
Acceptance Criteria:
- target file exists
- target file contains {goal_id}
Action Hint: {goal_name}
Expected Action Type: write_file
Reason: ui_input
Source: ui_input
Raw User Task:
```text
{task_text}
```
"""


def generate_round_from_task_input(task_text: str) -> dict[str, Any]:
    task_text = task_text.strip()
    if not task_text:
        return {
            "succeeded": False,
            "error": "请输入任务目标后再生成任务。",
            "steps": [],
        }

    GOAL_STATE.mkdir(parents=True, exist_ok=True)
    goal_text = build_next_goal_text(task_text)
    next_goal_path = GOAL_STATE / "NEXT_GOAL.md"
    next_goal_path.write_text(goal_text, encoding="utf-8")

    parse_result = run_workbench_script([str(GOAL_PARSER)], timeout=60)
    generate_result = run_workbench_script([str(ROUND_AUTO_GENERATOR)], timeout=120) if parse_result["succeeded"] else {
        "succeeded": False,
        "returncode": None,
        "stdout": "",
        "stderr": "goal_parser failed; round_auto_generator skipped.",
        "command": [sys.executable, str(ROUND_AUTO_GENERATOR)],
    }
    report = read_json_safe(GOAL_STATE / "ROUND_AUTO_GENERATION_RESULT.json", default={})
    round_id = str(report.get("round_id") or "")
    pending_round = write_ui_pending_round(round_id, task_text) if parse_result["succeeded"] and generate_result["succeeded"] else {}
    return {
        "succeeded": bool(parse_result["succeeded"] and generate_result["succeeded"]),
        "next_goal_path": rel(next_goal_path),
        "round_id": round_id,
        "task_id": report.get("task_id", ""),
        "pending_round": pending_round,
        "steps": [
            {"name": "write NEXT_GOAL.md", "succeeded": True, "stdout": rel(next_goal_path), "stderr": ""},
            {"name": "goal_parser", **parse_result},
            {"name": "round_auto_generator", **generate_result},
        ],
        "report": report,
    }


def runner_is_busy(state: dict[str, Any]) -> bool:
    runner_state = state.get("runner_state") if isinstance(state.get("runner_state"), dict) else refresh_ui_runner_state()
    return bool(runner_state.get("live") and runner_state.get("status") == "running")


def codex_output_artifacts_state(round_id: str) -> dict[str, Any]:
    output_dir = RUNTIME / "codex_tasks" / round_id / "codex_output"
    required = ["RESULT.json", "PATCH_SUMMARY.md", "TEST_OUTPUT.md", "CONCLUSION.md", "ROUND_SUMMARY.md"]
    present = [name for name in required if (output_dir / name).exists()]
    task_results_dir = output_dir / "TASK_RESULTS"
    task_results = list(task_results_dir.glob("*_RESULT.md")) if task_results_dir.exists() else []
    complete = len(present) == len(required) and bool(task_results)
    return {
        "output_dir": rel(output_dir),
        "exists": output_dir.exists(),
        "complete": complete,
        "present": present,
        "missing": [name for name in required if name not in present],
        "task_results_count": len(task_results),
    }


def feedback_waiting_status(state: dict[str, Any]) -> dict[str, str]:
    round_id = str(state.get("round_id") or "")
    queue_status = status_key(state.get("queue_status"))
    runner_state = state.get("runner_state") if isinstance(state.get("runner_state"), dict) else {}
    runner_live = bool(runner_state.get("live"))
    result_exists = bool(state.get("result_exists"))
    verification_passed = bool(state.get("verification_passed"))
    gate_status = status_key(state.get("gate_status"))
    codex_output = codex_output_artifacts_state(round_id)

    if queue_status in {"accepted", "completed"} or gate_status == "pass" or verification_passed:
        return {"label": "已通过", "key": "success", "detail": str(state.get("next_allowed_action") or "-")}
    if queue_status == "failed" or gate_status in {"fail", "failed"}:
        return {"label": "失败", "key": "failed", "detail": str(state.get("next_allowed_action") or "-")}
    if queue_status == "blocked":
        return {"label": "阻塞", "key": "blocked", "detail": str(state.get("next_allowed_action") or "-")}

    if queue_status == "running" or runner_live:
        if not codex_output["exists"]:
            detail = "等待 Codex 输出结果包。"
        elif codex_output["complete"] and not result_exists:
            detail = "已收到 Codex 输出，等待 Workbench intake / observer / Gate。"
        elif result_exists and gate_status in {"unknown", ""}:
            detail = "结果已归档，等待 verification / Gate。"
        else:
            detail = "后台 runner 仍在运行，等待最终反馈结果。"
        if not runner_live and queue_status == "running":
            detail = "队列仍为 running，但未检测到后台 runner；需要重新触发收敛或检查 Gate。 " + detail
            return {"label": "状态待收敛", "key": "warning", "detail": detail}
        return {"label": "运行中", "key": "running", "detail": detail}

    return {"label": status_label(queue_status), "key": queue_status, "detail": str(state.get("next_allowed_action") or "-")}


def run_git_command(args: list[str], timeout: int = 8) -> dict[str, Any]:
    git_path = shutil.which("git")
    if not git_path:
        return {
            "available": False,
            "returncode": None,
            "stdout": "",
            "stderr": "git 命令不在当前 PATH 中。",
        }
    completed = subprocess.run(
        [git_path] + args,
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )
    return {
        "available": True,
        "returncode": completed.returncode,
        "stdout": completed.stdout.strip(),
        "stderr": completed.stderr.strip(),
    }


def build_git_checkpoint_state(state: dict[str, Any]) -> dict[str, Any]:
    branch_result = run_git_command(["branch", "--show-current"])
    status_result = run_git_command(["status", "--short"])
    log_result = run_git_command(["log", "--oneline", "-5"])
    git_available = bool(branch_result.get("available"))
    round_id = str(state.get("round_id") or "UNKNOWN")
    checkpoint_name = f"checkpoint: before {round_id}"
    commands = "\n".join(
        [
            "git add .",
            f'git commit -m "{checkpoint_name}"',
            "git status",
            "git log --oneline -5",
        ]
    )
    status_text = str(status_result.get("stdout") or "")
    return {
        "git_available": git_available,
        "branch": branch_result.get("stdout") or "无法检测",
        "dirty": bool(status_text),
        "dirty_detail": status_text or "当前没有检测到未提交修改。",
        "checkpoint_name": checkpoint_name,
        "commands": commands,
        "last_log": log_result.get("stdout") or log_result.get("stderr") or "暂无 Git 日志。",
        "error": branch_result.get("stderr") if not git_available else "",
    }


def deployment_roadmap() -> list[dict[str, str]]:
    return [dict(item) for item in DEPLOYMENT_ROADMAP]


def queue_items() -> list[dict[str, Any]]:
    data = load_queue()
    rounds = data.get("rounds") if isinstance(data.get("rounds"), list) else []
    return [item for item in rounds if isinstance(item, dict)]


def round_id_of(item: dict[str, Any]) -> str:
    return str(item.get("id") or item.get("round_id") or item.get("name") or "")


def round_package_path(round_id: str, round_item: dict[str, Any]) -> Path:
    explicit = round_item.get("path")
    if explicit:
        candidate = ROOT / str(explicit)
        if candidate.exists():
            return candidate
    return ROOT / "workbench_execution_queue" / round_id


def find_round(round_id: str, items: list[dict[str, Any]]) -> dict[str, Any]:
    return next((item for item in items if round_id_of(item) == round_id), {})


def latest_round_id(items: list[dict[str, Any]], prefix: str = "") -> str:
    for item in reversed(items):
        round_id = round_id_of(item)
        if round_id and (not prefix or round_id.startswith(prefix)):
            return round_id
    return ""


def next_ready_round_id(items: list[dict[str, Any]] | None = None) -> str:
    items = items if items is not None else queue_items()
    pending_round = str(load_ui_pending_round().get("round_id") or "").strip()
    if pending_round:
        pending_item = find_round(pending_round, items)
        if status_key(pending_item.get("status")) in {"ready", "running"}:
            return pending_round
    current = str(load_queue().get("current_round") or "").strip()
    if current:
        return current
    for item in items:
        if status_key(item.get("status")) == "ready":
            round_id = round_id_of(item)
            if round_id:
                return round_id
    return ""


def start_ui_active_run(action: str, engine: str, round_id: str = "") -> dict[str, Any]:
    run_id = datetime.now().strftime("UI-RUN-%Y%m%d%H%M%S")
    state = {
        "run_id": run_id,
        "round_id": round_id,
        "action": action,
        "engine": engine,
        "status": "starting",
        "started_at": datetime.now().isoformat(timespec="seconds"),
        "finished_at": "",
    }
    write_json_safe(ui_active_run_path(), state)
    return state


def clear_ui_run_residue(round_id: str = "") -> list[str]:
    cleared: list[str] = []
    for path in [
        ITERATION_LOOP / "AUTO_ADVANCE_RESULT.json",
        ITERATION_LOOP / "CURRENT_ROUND.json",
        ITERATION_LOOP / "EXECUTION_REQUEST.json",
        ITERATION_LOOP / "EXECUTION_ENGINE_RESULT.json",
        ITERATION_LOOP / "NEXT_ALLOWED_ACTION.md",
        ITERATION_LOOP / "UI_RUNNER_STDOUT.log",
        ITERATION_LOOP / "UI_RUNNER_STDERR.log",
    ]:
        try:
            if path.exists():
                path.unlink()
                cleared.append(rel(path))
        except OSError:
            continue
    return cleared


def load_ui_active_run() -> dict[str, Any]:
    return read_json_safe(ui_active_run_path(), default={})


def load_ui_pending_round() -> dict[str, Any]:
    return read_json_safe(ui_pending_round_path(), default={})


def write_ui_pending_round(round_id: str, task_text: str = "") -> dict[str, Any]:
    round_id = str(round_id or "").strip()
    if not round_id:
        return {}
    state = {
        "round_id": round_id,
        "status": "pending_start",
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    if task_text:
        state["task_text"] = task_text
    write_json_safe(ui_pending_round_path(), state)
    return state


def update_ui_active_run_from_state(active_run: dict[str, Any], round_item: dict[str, Any]) -> dict[str, Any]:
    if not active_run:
        return {}
    queue_status = status_key(round_item.get("status"))
    updated = dict(active_run)
    if queue_status == "running":
        updated["status"] = "running"
    elif queue_status in {"accepted", "completed", "failed", "blocked"}:
        updated["status"] = queue_status
        if not updated.get("finished_at"):
            updated["finished_at"] = datetime.now().isoformat(timespec="seconds")
    if updated != active_run:
        write_json_safe(ui_active_run_path(), updated)
    return updated


def observed_round_id(items: list[dict[str, Any]]) -> str:
    active_run = load_ui_active_run()
    active_round = str(active_run.get("round_id") or "").strip()
    active_status = status_key(active_run.get("status"))
    pending_round = str(load_ui_pending_round().get("round_id") or "").strip()
    active_queue_status = status_key(find_round(active_round, items).get("status")) if active_round else ""
    active_is_final = active_status in {"accepted", "completed", "failed", "blocked"} or active_queue_status in {
        "accepted",
        "completed",
        "failed",
        "blocked",
    }
    if pending_round and (not active_round or active_is_final):
        return pending_round
    if active_round:
        return active_round
    queue = load_queue()
    current_round = str(queue.get("current_round") or "").strip()
    if current_round:
        return current_round
    latest_codex = latest_round_id(items, prefix="ROUND-CODEX")
    if latest_codex:
        return latest_codex
    latest_any = latest_round_id(items)
    return latest_any or "unknown"


def execution_result_for_round(round_id: str, round_item: dict[str, Any]) -> dict[str, Any]:
    execution_mode = status_key(round_item.get("execution_mode"))
    codex_result_path = RUNTIME / "codex_tasks" / round_id / "CODEX_EXECUTION_RESULT.json"
    codex_result = read_json_safe(codex_result_path, default={})
    if codex_result:
        return codex_result
    if execution_mode == "codex" or round_id.startswith("ROUND-CODEX"):
        return {}
    return read_json_safe(ITERATION_LOOP / "EXECUTION_ENGINE_RESULT.json", default={})


def read_round_scoped_json(round_id: str, filename: str, global_path: Path) -> dict[str, Any]:
    if round_id:
        scoped_path = RESULTS / round_id / filename
        scoped = read_json_safe(scoped_path, default={})
        if scoped:
            scoped["_source_path"] = rel(scoped_path)
            return scoped
    global_data = read_json_safe(global_path, default={})
    if not global_data:
        return {}
    data_round_id = str(global_data.get("round_id") or "").strip()
    if round_id and data_round_id and data_round_id != round_id:
        return {
            "round_id": round_id,
            "status": "unknown",
            "gate_status": "unknown",
            "next_allowed_action": "暂无当前轮验收结果",
            "passed": False,
            "reasons": [f"全局状态属于其他 round：{data_round_id}"],
            "_stale_global_round_id": data_round_id,
            "_source_path": rel(global_path),
        }
    global_data["_source_path"] = rel(global_path)
    return global_data


def marker_path_for(round_item: dict[str, Any], result: dict[str, Any]) -> str:
    explicit = round_item.get("local_safe_target") or round_item.get("output_path")
    if explicit:
        return str(explicit)
    files_changed = result.get("files_changed") if isinstance(result.get("files_changed"), list) else []
    marker = next((str(item) for item in files_changed if "round_test_005_marker.txt" in str(item)), "")
    return marker or "runtime/test_creation/round_test_005_marker.txt"


def parse_task_ids(task_list_text: str) -> list[str]:
    tasks: list[str] = []
    seen: set[str] = set()
    for match in re.finditer(r"\b(TASK-[A-Z0-9][A-Z0-9_-]*)\b", task_list_text):
        task_id = match.group(1).rstrip(":")
        if task_id not in seen:
            tasks.append(task_id)
            seen.add(task_id)
    return tasks


def current_task_id(state: dict[str, Any]) -> str:
    round_item = state.get("round_item") if isinstance(state.get("round_item"), dict) else {}
    request = state.get("request") if isinstance(state.get("request"), dict) else {}
    result = state.get("result") if isinstance(state.get("result"), dict) else {}
    return str(
        request.get("task_id")
        or result.get("task_id")
        or round_item.get("task_id")
        or ""
    )


def task_progress_state(state: dict[str, Any]) -> dict[str, Any]:
    round_id = str(state.get("round_id") or "unknown")
    package_path = round_package_path(round_id, state.get("round_item", {}))
    tasks = parse_task_ids(read_text_safe(package_path / "TASK_LIST.md", default=""))
    task_id = current_task_id(state)
    total = len(tasks)
    queue_status = status_key(state.get("queue_status"))
    task_results_dir = RESULTS / round_id / "TASK_RESULTS"
    completed = len(list(task_results_dir.glob("*_RESULT.md"))) if task_results_dir.exists() else 0

    if total and queue_status in {"accepted", "completed"}:
        index = total
    elif total and task_id in tasks:
        index = tasks.index(task_id) + 1
    elif total:
        index = min(completed + 1, total)
    else:
        index = 0

    percent = int(round((index / total) * 100)) if total else 0
    return {
        "task_id": task_id or "未识别",
        "index": index,
        "total": total,
        "percent": percent,
        "label": f"TASK {index} / {total}" if total else "暂无任务列表",
        "detail": task_id or rel(package_path / "TASK_LIST.md"),
    }


def round_group_progress_state(state: dict[str, Any]) -> dict[str, Any]:
    round_id = str(state.get("round_id") or "unknown")
    group = round_group_key(round_id)
    queue_rounds = {round_id_of(item) for item in state.get("queue_items", []) if round_id_of(item)}
    dir_rounds = {path.name for path in (ROOT / "workbench_execution_queue").glob(f"ROUND-{group}-*") if path.is_dir()}
    rounds = sorted(queue_rounds | dir_rounds | {round_id}, key=round_sort_key)
    if round_id in rounds:
        index = rounds.index(round_id) + 1
    else:
        index = 0
    total = max([round_number(item) for item in rounds] or [0])
    group_label = ROUND_GROUP_LABELS.get(group, f"{group} 轮次组")
    return {
        "group": group,
        "group_label": group_label,
        "index": index,
        "total": total,
        "label": f"{group_label}：{round_id} / {total:03d}" if total else f"{group_label}：{round_id}",
        "detail": f"同组已识别 {len(rounds)} 个 Round，列表位置 {index or '-'}",
    }


def blueprint_position_state(state: dict[str, Any]) -> dict[str, str]:
    round_id = str(state.get("round_id") or "unknown")
    group = round_group_key(round_id)
    overview = load_project_overview()
    default_path = BLUEPRINT_PATH_BY_GROUP.get(group, "项目蓝图 → 未归类层 → 当前执行点")
    phase = str(overview.get("phase") or "unknown")
    strategy = str(overview.get("strategy") or "unknown")
    return {
        "path": default_path,
        "detail": f"当前阶段：{phase}；当前策略：{strategy}",
    }


def current_operation_status(state: dict[str, Any]) -> dict[str, str]:
    queue_status = status_key(state.get("queue_status"))
    gate_status = status_key(state.get("gate_status"))
    next_action = str(state.get("next_allowed_action") or "").lower()
    verification_passed = bool(state.get("verification_passed"))

    if "human" in next_action or "manual" in next_action:
        label = "等待人工"
        key = "blocked"
    elif queue_status == "running":
        label = "运行中"
        key = "running"
    elif queue_status in {"accepted", "completed"} or gate_status == "pass" or verification_passed:
        label = "已通过"
        key = "success"
    elif queue_status == "failed" or gate_status in {"fail", "failed"}:
        label = "失败"
        key = "failed"
    elif queue_status == "blocked" or "blocked" in next_action:
        label = "阻塞"
        key = "blocked"
    else:
        label = status_label(queue_status)
        key = queue_status
    return {"label": label, "key": key, "detail": str(state.get("next_allowed_action") or "-")}


def current_operation_status(state: dict[str, Any]) -> dict[str, str]:
    queue_status = status_key(state.get("queue_status"))
    gate_status = status_key(state.get("gate_status"))
    next_action = str(state.get("next_allowed_action") or "").lower()
    verification_passed = bool(state.get("verification_passed"))
    runner_state = state.get("runner_state") if isinstance(state.get("runner_state"), dict) else {}
    runner_live = bool(runner_state.get("live"))

    if "human" in next_action or "manual" in next_action:
        return {"label": "等待人工", "key": "blocked", "detail": str(state.get("next_allowed_action") or "-")}
    if queue_status == "running":
        if runner_live:
            return {"label": "运行中", "key": "running", "detail": str(state.get("next_allowed_action") or "-")}
        return {"label": "状态残留", "key": "warning", "detail": "queue 仍为 running，但后台 runner 进程已结束"}
    if queue_status in {"accepted", "completed"} or gate_status == "pass" or verification_passed:
        return {"label": "已通过", "key": "success", "detail": str(state.get("next_allowed_action") or "-")}
    if queue_status == "failed" or gate_status in {"fail", "failed"}:
        return {"label": "失败", "key": "failed", "detail": str(state.get("next_allowed_action") or "-")}
    if queue_status == "blocked" or "blocked" in next_action:
        return {"label": "阻塞", "key": "blocked", "detail": str(state.get("next_allowed_action") or "-")}
    return {"label": status_label(queue_status), "key": queue_status, "detail": str(state.get("next_allowed_action") or "-")}


def current_operation_status(state: dict[str, Any]) -> dict[str, str]:
    queue_status = status_key(state.get("queue_status"))
    gate_status = status_key(state.get("gate_status"))
    next_action = str(state.get("next_allowed_action") or "").lower()
    verification_passed = bool(state.get("verification_passed"))

    if queue_status == "running":
        return feedback_waiting_status(state)
    if "human" in next_action or "manual" in next_action:
        return {"label": "等待人工", "key": "blocked", "detail": str(state.get("next_allowed_action") or "-")}
    if queue_status in {"accepted", "completed"} or gate_status == "pass" or verification_passed:
        return {"label": "已通过", "key": "success", "detail": str(state.get("next_allowed_action") or "-")}
    if queue_status == "failed" or gate_status in {"fail", "failed"}:
        return {"label": "失败", "key": "failed", "detail": str(state.get("next_allowed_action") or "-")}
    if queue_status == "blocked" or "blocked" in next_action:
        return {"label": "阻塞", "key": "blocked", "detail": str(state.get("next_allowed_action") or "-")}
    return {"label": status_label(queue_status), "key": queue_status, "detail": str(state.get("next_allowed_action") or "-")}


def dashboard_step(
    name: str,
    status: str,
    evidence: str,
    detail: str,
    owner: str = "Workbench",
) -> dict[str, str]:
    return {
        "环节": name,
        "状态": status,
        "负责人": owner,
        "证据": evidence,
        "说明": detail,
    }


def _step_status_label(key: str) -> str:
    labels = {
        "done": "完成",
        "running": "运行中",
        "waiting": "等待",
        "failed": "失败",
        "blocked": "阻塞",
        "warning": "需收敛",
        "skipped": "跳过",
    }
    return labels.get(key, key)


def _dashboard_status(
    completed: bool,
    active: bool = False,
    failed: bool = False,
    blocked: bool = False,
    warning: bool = False,
    skipped: bool = False,
) -> str:
    if failed:
        return _step_status_label("failed")
    if blocked:
        return _step_status_label("blocked")
    if warning:
        return _step_status_label("warning")
    if skipped:
        return _step_status_label("skipped")
    if completed:
        return _step_status_label("done")
    if active:
        return _step_status_label("running")
    return _step_status_label("waiting")


def compact_detail(*values: Any, fallback: str = "-") -> str:
    parts: list[str] = []
    for value in values:
        if isinstance(value, list):
            parts.extend(str(item).strip() for item in value if str(item).strip())
        elif isinstance(value, dict):
            nested = value.get("reasons") or value.get("errors") or value.get("reason") or value.get("status")
            if nested:
                parts.append(str(nested).strip())
        elif value is not None and str(value).strip():
            parts.append(str(value).strip())
    detail = "; ".join(parts) if parts else fallback
    return detail[:600] + "..." if len(detail) > 600 else detail


def round_scoped_json_path(round_id: str, filename: str, fallback_dir: Path | None = None) -> Path:
    result_path = RESULTS / round_id / filename
    if result_path.exists():
        return result_path
    if fallback_dir is not None:
        fallback = fallback_dir / filename
        if fallback.exists():
            return fallback
    return result_path


def execution_dashboard_rows(state: dict[str, Any]) -> list[dict[str, str]]:
    round_id = str(state.get("round_id") or "unknown")
    active_run = state.get("active_run") if isinstance(state.get("active_run"), dict) else {}
    queue_status = status_key(state.get("queue_status"))
    gate_status = status_key(state.get("gate_status"))
    execution_mode = status_key(state.get("execution_mode"))
    runner_state = state.get("runner_state") if isinstance(state.get("runner_state"), dict) else {}
    runner_live = bool(runner_state.get("live"))
    execution_result = state.get("execution_result") if isinstance(state.get("execution_result"), dict) else {}
    result = state.get("result") if isinstance(state.get("result"), dict) else {}
    verification = state.get("verification") if isinstance(state.get("verification"), dict) else {}
    gate = state.get("gate") if isinstance(state.get("gate"), dict) else {}
    round_item = state.get("round_item") if isinstance(state.get("round_item"), dict) else {}

    round_dir = round_package_path(round_id, round_item)
    codex_task_dir = RUNTIME / "codex_tasks" / round_id
    codex_output = codex_output_artifacts_state(round_id)
    intake_status = status_key(result.get("intake_status") or result.get("status"))
    verification_status = status_key(verification.get("status") or state.get("verification_status"))
    execution_status = status_key(execution_result.get("status"))
    execution_returncode = execution_result.get("returncode")
    gate_reasons = gate.get("reasons") if isinstance(gate.get("reasons"), list) else []
    observer_path = codex_task_dir / "codex_output" / "OBSERVER_FILE_CHANGES.json"
    if not observer_path.exists():
        observer_path = OBSERVER / "LATEST_FILE_CHANGES.json"
    observer = read_json_safe(observer_path, default={})
    observer_files = observer.get("changed_files") if isinstance(observer.get("changed_files"), list) else []
    observer_task_files = observer.get("task_changed_files") if isinstance(observer.get("task_changed_files"), list) else []
    observer_runtime_files = observer.get("workbench_runtime_files") if isinstance(observer.get("workbench_runtime_files"), list) else []
    observer_external_files = observer.get("external_workspace_changes") if isinstance(observer.get("external_workspace_changes"), list) else []
    observer_exists = observer_path.exists()
    scope_path = round_scoped_json_path(round_id, "SCOPE_CHECK.json")
    scope = read_json_safe(scope_path, default={})
    scope_status = status_key(scope.get("status"))
    scope_passed = bool(scope.get("passed")) or scope_status == "passed"
    scope_changed = scope.get("changed_files") if isinstance(scope.get("changed_files"), list) else []
    scope_runtime = scope.get("workbench_runtime_files") if isinstance(scope.get("workbench_runtime_files"), list) else []
    scope_external = scope.get("external_workspace_changes") if isinstance(scope.get("external_workspace_changes"), list) else []

    is_codex_round = execution_mode == "codex" or round_id.startswith("ROUND-CODEX")
    queue_final = queue_status in {"accepted", "completed", "failed", "blocked"}
    gate_finished = gate_status in {"pass", "fail", "failed"}
    verification_finished = bool(state.get("verification_passed")) or verification_status in {"passed", "failed", "fail"}
    result_exists = bool(state.get("result_exists"))
    execution_started = execution_status not in {"", "unknown"} or runner_live or queue_status == "running" or result_exists
    codex_core_complete = bool(codex_output.get("complete") or set(codex_output.get("present", [])) >= {"RESULT.json", "PATCH_SUMMARY.md", "TEST_OUTPUT.md", "CONCLUSION.md"})
    codex_output_skipped = not is_codex_round and (queue_final or gate_finished or execution_started)
    observer_skipped = queue_final and gate_finished and not observer_exists
    verification_skipped = queue_final and gate_finished and verification_status == "unknown"
    scope_skipped = queue_final and gate_finished and not scope_path.exists()

    rows = [
        dashboard_step(
            "1. 当前任务开始",
            _dashboard_status(bool(active_run.get("started_at"))),
            rel(ui_active_run_path()),
            compact_detail(
                f"run_id={active_run.get('run_id', '-')}",
                f"round_id={round_id}",
                f"started_at={active_run.get('started_at', '-')}",
            ),
        ),
        dashboard_step(
            "2. Codex 执行",
            _dashboard_status(
                execution_status in {"codex_execution_completed", "completed"} or execution_returncode == 0 or codex_core_complete,
                active=runner_live and execution_mode == "codex" and not codex_core_complete,
                failed=execution_status in {"codex_execution_failed", "failed", "execution_failed"},
                blocked=execution_status == "blocked",
            ),
            rel(codex_task_dir / "CODEX_EXECUTION_RESULT.json"),
            compact_detail(execution_result.get("reason"), f"execution_status={execution_status or '-'}", f"returncode={execution_returncode}"),
            owner="Codex CLI",
        ),
        dashboard_step(
            "3. codex_output 出现",
            _dashboard_status(
                codex_output["complete"],
                active=is_codex_round and runner_live and codex_output["exists"] and not codex_output["complete"],
                skipped=codex_output_skipped,
            ),
            str(codex_output["output_dir"]),
            (
                "not_applicable=local_action"
                if codex_output_skipped
                else f"present={len(codex_output['present'])}; missing={', '.join(codex_output['missing']) or '-'}; task_results={codex_output['task_results_count']}"
            ),
            owner="Codex",
        ),
        dashboard_step(
            "4. runner 不再卡死",
            _dashboard_status(
                execution_started and not runner_live and (codex_core_complete or queue_final or gate_finished),
                active=runner_live or (queue_status == "running" and not queue_final),
                failed=execution_status in {"codex_execution_failed", "failed", "execution_failed"},
                warning=queue_status == "running" and not runner_live and not gate_finished,
            ),
            rel(ITERATION_LOOP / "UI_RUNNER_STATE.json"),
            f"pid={runner_state.get('pid', '-')}; live={runner_live}; queue_status={queue_status}; final={queue_final}",
        ),
        dashboard_step(
            "5. Intake 归档结果",
            _dashboard_status(result_exists and intake_status in {"collected", "blocked"}, active=codex_output["complete"] and not result_exists, blocked=intake_status == "blocked"),
            rel(RESULTS / round_id / "RESULT.json"),
            compact_detail(result.get("reason"), result.get("errors"), f"intake_status={intake_status or '-'}"),
        ),
        dashboard_step(
            "6. Observer 记录文件变化",
            _dashboard_status(
                observer_exists,
                active=result_exists and not observer_exists and not gate_finished and not queue_final,
                skipped=observer_skipped,
            ),
            rel(observer_path),
            (
                f"observer_status=not_applicable_or_settled; settled_by_gate={gate_status}"
                if observer_skipped
                else
                f"raw={len(observer.get('raw_changed_files', observer_files))}; "
                f"task={len(observer_task_files)}; runtime={len(observer_runtime_files)}; "
                f"external={len(observer_external_files)}; "
                f"source={'round-scoped' if 'codex_tasks' in rel(observer_path).replace(chr(92), '/') else 'latest'}"
            ),
        ),
        dashboard_step(
            "7. Verification 独立验证",
            _dashboard_status(
                bool(state.get("verification_passed")),
                active=result_exists and not verification_finished and not gate_finished and not queue_final,
                failed=verification_status in {"failed", "fail"},
                skipped=verification_skipped,
            ),
            str(state.get("verification_path") or rel(VERIFICATION / "VERIFICATION_RESULT.json")),
            (
                f"verification_status=unknown; settled_by_gate={gate_status}; queue_status={queue_status}"
                if verification_skipped
                else compact_detail(verification.get("reasons"), verification.get("errors"), f"verification_status={verification_status or '-'}")
            ),
        ),
        dashboard_step(
            "8. Scope scanner 范围检查",
            _dashboard_status(
                scope_passed,
                active=result_exists and not scope_path.exists() and not gate_finished and not queue_final,
                failed=scope_status in {"failed", "fail"} or scope.get("scope_clean") is False,
                skipped=scope_skipped,
            ),
            rel(scope_path),
            (
                f"scope_status=unknown; settled_by_gate={gate_status}; task=0; runtime=0; external=0"
                if scope_skipped
                else compact_detail(
                    scope.get("reasons"),
                    scope.get("warnings"),
                    scope.get("errors"),
                    f"scope_status={scope_status or '-'}",
                    f"task={len(scope_changed)}; runtime={len(scope_runtime)}; external={len(scope_external)}",
                )
            ),
        ),
        dashboard_step(
            "9. Gate 判定",
            _dashboard_status(gate_status == "pass", active=verification_finished and not gate_finished, failed=gate_status in {"fail", "failed"}),
            str(state.get("gate_path") or rel(VERIFICATION / "GATE_DECISION.json")),
            compact_detail(gate_reasons, f"gate_status={gate_status or '-'}", f"next={state.get('next_allowed_action') or '-'}"),
        ),
        dashboard_step(
            "10. Queue 最终收敛",
            _dashboard_status(queue_status in {"accepted", "completed"}, active=gate_status == "pass" and not queue_final, failed=queue_status == "failed", blocked=queue_status == "blocked", warning=queue_status == "running" and gate_finished),
            rel(EXECUTION_QUEUE),
            f"queue_status={queue_status}; current_round={load_queue().get('current_round', '-')}",
        ),
    ]
    return rows


def execution_dashboard_summary(rows: list[dict[str, str]]) -> dict[str, Any]:
    total = len(rows)
    done = sum(1 for row in rows if row.get("状态") == "完成")
    skipped = sum(1 for row in rows if row.get("状态") == "跳过")
    resolved = done + skipped
    failed = [row for row in rows if row.get("状态") in {"失败", "阻塞", "需收敛"}]
    running = [row for row in rows if row.get("状态") == "运行中"]
    waiting = [row for row in rows if row.get("状态") == "等待"]
    if failed:
        overall = "失败/需处理"
    elif resolved == total:
        overall = "OK"
    elif running:
        overall = "运行中"
    else:
        overall = "等待"
    current = (failed or running or waiting or rows[-1:])[0]
    return {
        "total": total,
        "done": done,
        "skipped": skipped,
        "resolved": resolved,
        "percent": int(round((resolved / total) * 100)) if total else 0,
        "overall": overall,
        "current_step": current.get("环节", "-"),
        "current_status": current.get("状态", "-"),
        "current_detail": current.get("说明", "-"),
    }


def dashboard_status_class(status: str) -> str:
    if status == "完成":
        return "done"
    if status == "运行中":
        return "running"
    if status in {"失败", "阻塞"}:
        return "failed"
    if status == "需收敛":
        return "warning"
    if status == "跳过":
        return "skipped"
    return "waiting"


def render_execution_stepper_html(rows: list[dict[str, str]]) -> str:
    steps: list[str] = []
    for row in rows:
        name = str(row.get("环节") or "-")
        status = str(row.get("状态") or "-")
        css_class = dashboard_status_class(status)
        short_name = html.escape(re.sub(r"^\d+\.\s*", "", name))
        safe_status = html.escape(status)
        steps.append(
            f'<div class="flow-step {css_class}"><div class="flow-dot"></div><div class="flow-name">{short_name}</div><div class="flow-status">{safe_status}</div></div>'
        )
    return '<div class="flow-stepper">' + "".join(steps) + "</div>"


def execution_lifecycle_status(state: dict[str, Any], summary: dict[str, Any]) -> dict[str, str]:
    active_run = state.get("active_run") if isinstance(state.get("active_run"), dict) else {}
    runner_state = state.get("runner_state") if isinstance(state.get("runner_state"), dict) else {}
    queue_status = status_key(state.get("queue_status"))
    gate_status = status_key(state.get("gate_status"))
    runner_live = bool(runner_state.get("live"))
    started = bool(active_run.get("started_at"))
    queue_final = queue_status in {"accepted", "completed", "failed", "blocked"}
    gate_final = gate_status in {"pass", "fail", "failed"}
    finished_at = str(active_run.get("finished_at") or "").strip()

    if queue_status == "ready" and not runner_live:
        return {
            "phase": "ready",
            "css": "started",
            "title": "未开始：等待点击开始运行",
            "detail": f"runner_live=False; queue=ready; gate={gate_status}; 当前 round 已生成但还没有进入 runner。",
        }
    if not started:
        return {
            "phase": "not_started",
            "css": "started",
            "title": "尚未确认开始",
            "detail": "还没有本次 UI_ACTIVE_RUN started_at，点击开始执行后才进入本次任务观察。",
        }
    if runner_live:
        return {
            "phase": "running",
            "css": "running",
            "title": "进行中",
            "detail": f"runner pid={runner_state.get('pid', '-')}; 当前卡点={summary.get('current_step', '-')}; 状态={summary.get('current_status', '-')}",
        }
    if queue_final:
        if queue_status in {"accepted", "completed"}:
            css = "accepted"
            title = "已结束：Accepted"
        elif queue_status == "failed":
            css = "failed"
            title = "已结束：Failed"
        else:
            css = "blocked"
            title = "已结束：Blocked"
        return {
            "phase": "ended",
            "css": css,
            "title": title,
            "detail": (
                f"round={state.get('round_id', '-')}; queue={queue_status}; gate={gate_status}; "
                f"runner_live=False; finished={finished_at or '-'}; 收敛={summary.get('resolved', 0)}/{summary.get('total', 0)}"
            ),
        }
    if gate_final:
        return {
            "phase": "settling",
            "css": "running",
            "title": "Gate 已出结果，等待 Queue 收敛",
            "detail": f"gate={gate_status}; queue={queue_status}; runner_live=False; 当前卡点={summary.get('current_step', '-')}",
        }
    return {
        "phase": "settling",
        "css": "running",
        "title": "已开始，等待后续反馈",
        "detail": f"runner_live=False; queue={queue_status}; gate={gate_status}; 当前卡点={summary.get('current_step', '-')}",
    }


def render_lifecycle_banner_html(status: dict[str, str]) -> str:
    css_class = html.escape(str(status.get("css") or "running"))
    title = html.escape(str(status.get("title") or "-"))
    detail = html.escape(str(status.get("detail") or "-"))
    return f'<div class="lifecycle-banner {css_class}"><div class="lifecycle-title">{title}</div><div class="lifecycle-detail">{detail}</div></div>'


def dashboard_should_auto_refresh(state: dict[str, Any]) -> bool:
    active_run = state.get("active_run") if isinstance(state.get("active_run"), dict) else {}
    runner_state = state.get("runner_state") if isinstance(state.get("runner_state"), dict) else {}
    queue_status = status_key(state.get("queue_status"))
    gate_status = status_key(state.get("gate_status"))
    active_started = bool(active_run.get("started_at"))
    active_finished = bool(active_run.get("finished_at"))
    if queue_status in {"accepted", "completed", "failed", "blocked"}:
        return False
    if gate_status in {"pass", "fail", "failed"}:
        return True
    if bool(runner_state.get("live")):
        return True
    if queue_status == "running":
        return True
    if queue_status == "ready" and not active_started:
        return False
    return bool(active_started and not active_finished)


def load_current_state() -> dict[str, Any]:
    items = queue_items()
    round_id = observed_round_id(items)
    round_item = find_round(round_id, items)
    active_run = update_ui_active_run_from_state(load_ui_active_run(), round_item)
    runner_state = refresh_ui_runner_state()
    result_path = RESULTS / round_id / "RESULT.json"
    result = read_json_safe(result_path, default={})
    verification = read_round_scoped_json(round_id, "VERIFICATION_RESULT.json", VERIFICATION / "VERIFICATION_RESULT.json")
    gate = read_round_scoped_json(round_id, "GATE_DECISION.json", VERIFICATION / "GATE_DECISION.json")
    auto = read_json_safe(ITERATION_LOOP / "AUTO_ADVANCE_RESULT.json", default={})
    request = read_json_safe(ITERATION_LOOP / "EXECUTION_REQUEST.json", default={})
    execution_result = execution_result_for_round(round_id, round_item)

    marker_path = marker_path_for(round_item, result)
    return {
        "round_id": round_id,
        "round_item": round_item,
        "queue_status": round_item.get("status", "unknown"),
        "runner_mode": auto.get("mode", request.get("mode", "unknown")),
        "execution_mode": round_item.get("execution_mode") or request.get("execution_mode") or execution_result.get("execution_mode") or "unknown",
        "dry_run": auto.get("dry_run", request.get("dry_run", "-")),
        "marker_path": marker_path,
        "marker_exists": (ROOT / marker_path).exists(),
        "result_path": rel(result_path),
        "result_exists": result_path.exists(),
        "verification_status": verification.get("status", "unknown"),
        "verification_passed": verification.get("passed", False),
        "gate_status": gate.get("gate_status", "unknown"),
        "next_allowed_action": gate.get("next_allowed_action") or read_text_safe(ITERATION_LOOP / "NEXT_ALLOWED_ACTION.md", default="unknown", limit=500),
        "auto_status": auto.get("status", "unknown"),
        "runner_state": runner_state,
        "runner_live": bool(runner_state.get("live")),
        "queue_items": items,
        "result": result,
        "verification": verification,
        "gate": gate,
        "verification_path": verification.get("_source_path", rel(VERIFICATION / "VERIFICATION_RESULT.json")),
        "gate_path": gate.get("_source_path", rel(VERIFICATION / "GATE_DECISION.json")),
        "scope_check_path": rel((RESULTS / round_id / "SCOPE_CHECK.json") if (RESULTS / round_id / "SCOPE_CHECK.json").exists() else VERIFICATION / "SCOPE_CHECK.json"),
        "auto": auto,
        "request": request,
        "execution_result": execution_result,
        "active_run": active_run,
    }


def render_header(state: dict[str, Any]) -> None:
    st.markdown(
        f"""
        <div class="header-band">
          <div class="eyebrow">执行控制室</div>
          <div class="headline">Workbench 执行治理控制台</div>
          <div class="subtle">受控执行入口：展示队列、执行证据、验证结果、Gate 决策；按钮只触发 runner，不直接修改 queue。</div>
          <div style="margin-top:10px">
            {status_badge(state["queue_status"])}
            {status_badge(state["verification_status"])}
            {status_badge(state["gate_status"])}
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("当前轮次", state["round_id"])
    c2.metric("队列状态", status_label(state["queue_status"]))
    c3.metric("Runner 模式", state["runner_mode"])
    c4.metric("执行模式", state["execution_mode"])
    c5.metric("验收判定", status_label(state["gate_status"]))
    st.info(f"下一步允许动作：{state['next_allowed_action']}")


def render_top_anchor_nav() -> None:
    st.markdown(
        """
        <div class="top-anchor-nav">
          <a href="#progress-center">进度</a>
          <a href="#issue-process">问题</a>
          <a href="#decision-panel">决策</a>
          <a href="#evidence-panel">证据</a>
          <a href="#git-checkpoint">Git</a>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_status_color_legend() -> None:
    st.markdown(
        """
        <div class="status-legend">
          <strong>状态颜色：</strong>
          <span style="color:#15803d;font-weight:700">✔ 成功</span>
          · <span style="color:#b91c1c;font-weight:700">❌ 失败</span>
          · <span style="color:#ca8a04;font-weight:700">⚠ 风险</span>
          · <span style="color:#0369a1;font-weight:700">🔄 处理中</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_focus_mode_toggle() -> bool:
    return st.toggle("专注模式：只看当前 Task / 当前错误 / 当前建议", value=False)


def render_focus_mode(state: dict[str, Any]) -> None:
    task_progress = task_progress_state(state)
    issue = build_issue_process_state(state)
    st.markdown('<div class="section-title">专注模式</div>', unsafe_allow_html=True)
    render_status_color_legend()
    st.markdown(
        f"""
        <div class="focus-card">
          <div class="focus-label">当前 Task</div>
          <div class="focus-value">{task_progress["label"]}</div>
          <div class="progress-sub">{task_progress["detail"]}</div>
        </div>
        <div class="focus-card">
          <div class="focus-label">当前错误</div>
          <div class="focus-value">{issue["current_error"]}</div>
          <div class="progress-sub">Gate：{status_label(issue["gate_status"])}；验证：{status_label(issue["verification_status"])}</div>
        </div>
        <div class="focus-card">
          <div class="focus-label">当前建议</div>
          <div class="focus-value">{issue["api_recommended"]}</div>
          <div class="progress-sub">API 决策：{issue["api_decision"]}；Workbench 采用：{issue["applied_action"]}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_task_input_panel(state: dict[str, Any]) -> None:
    busy = runner_is_busy(state)
    st.markdown('<div class="section-title">任务输入与执行控制</div>', unsafe_allow_html=True)
    with st.expander("任务输入入口", expanded=True):
        task_text = st.text_area(
            "请输入任务目标",
            height=120,
            placeholder="例如：\n- 修复订单解析问题\n- 优化 dispatch 逻辑\n- 新增 API 验证",
            key="task_goal_input",
        )
        task_text_clean = task_text.strip()

        c1, c2 = st.columns(2)
        generate_clicked = c1.button(
            "生成任务",
            disabled=not task_text_clean,
            use_container_width=True,
            key="generate_round_from_task_input",
        )
        execute_clicked = c2.button(
            "开始执行",
            disabled=busy,
            use_container_width=True,
            key="start_runner_from_task_input",
        )

        if not task_text_clean:
            st.caption("未输入任务时不会生成 Round。")
        if busy:
            st.warning("当前 runner 处于运行中，已禁止重复点击开始执行。")

        if not busy and status_key(state.get("queue_status")) == "running":
            st.warning("队列仍显示 running，但未检测到后台 runner 进程。通常是上一次执行结束后状态未收敛，可刷新或重新触发一次验收。")

        if generate_clicked:
            with st.spinner("正在写入 NEXT_GOAL.md 并生成 Round..."):
                generation = generate_round_from_task_input(task_text_clean)
            if generation["succeeded"]:
                st.success(f"任务已生成：{generation.get('round_id') or '未知 Round'}")
            else:
                st.error(generation.get("error") or "任务生成失败。")
            with st.expander("生成过程输出", expanded=not generation["succeeded"]):
                st.write(f"NEXT_GOAL：{generation.get('next_goal_path', '-')}")
                for step in generation.get("steps", []):
                    st.markdown(f"**{step.get('name', '-')}**")
                    if step.get("stdout"):
                        st.code(str(step.get("stdout")), language="text")
                    if step.get("stderr"):
                        st.code(str(step.get("stderr")), language="text")
                if generation.get("report"):
                    st.json(generation["report"])

        if execute_clicked:
            with st.spinner("正在启动 round_queue_runner.py --auto-loop --mode execute..."):
                result = trigger_runner("run_auto_loop")
            if result["succeeded"]:
                st.success("执行已完成或 runner 已正常返回。")
            else:
                st.error(f"执行启动失败，返回码：{result['returncode']}")
            with st.expander("执行输出", expanded=not result["succeeded"]):
                st.code(result["stdout"] or "（无标准输出）", language="text")
                if result["stderr"]:
                    st.code(result["stderr"], language="text")

        c3, c4, c5 = st.columns(3)
        c3.metric("当前 Round ID", state["round_id"])
        c4.metric("当前状态", current_operation_status(state)["label"] if not busy else "运行中")
        c5.metric("当前执行模式", state["execution_mode"] if state["execution_mode"] != "unknown" else "空闲")


def render_task_input_panel(state: dict[str, Any]) -> None:
    busy = runner_is_busy(state)
    operation_status = current_operation_status(state)
    st.markdown('<div class="section-title">任务输入与执行控制</div>', unsafe_allow_html=True)
    with st.expander("任务输入入口", expanded=True):
        task_text = st.text_area(
            "请输入任务目标",
            height=120,
            placeholder="例如：\n- 修复订单解析问题\n- 创建 sandbox_projects/demo/index.html\n- 新增 API 验证",
            key="task_goal_input",
        )
        task_text_clean = task_text.strip()

        c1, c2 = st.columns(2)
        generate_clicked = c1.button(
            "生成任务",
            disabled=not task_text_clean,
            use_container_width=True,
            key="generate_round_from_task_input",
        )
        execute_clicked = c2.button(
            "开始执行",
            disabled=busy,
            use_container_width=True,
            key="start_runner_from_task_input",
        )

        if not task_text_clean:
            st.caption("未输入任务时不会生成 Round。")
        if busy:
            st.warning(f"当前 runner 仍在运行，已禁止重复点击开始执行。当前阶段：{operation_status['detail']}")
        if not busy and status_key(state.get("queue_status")) == "running":
            st.warning(f"当前 Round 仍是 running，但未检测到后台 runner。当前阶段：{operation_status['detail']}")

        if generate_clicked:
            with st.spinner("正在写入 NEXT_GOAL.md 并生成 Round..."):
                generation = generate_round_from_task_input(task_text_clean)
            if generation["succeeded"]:
                st.success(f"任务已生成：{generation.get('round_id') or '未知 Round'}")
            else:
                st.error(generation.get("error") or "任务生成失败。")
            with st.expander("生成过程输出", expanded=not generation["succeeded"]):
                st.write(f"NEXT_GOAL：{generation.get('next_goal_path', '-')}")
                for step in generation.get("steps", []):
                    st.markdown(f"**{step.get('name', '-')}**")
                    if step.get("stdout"):
                        st.code(str(step.get("stdout")), language="text")
                    if step.get("stderr"):
                        st.code(str(step.get("stderr")), language="text")
                if generation.get("report"):
                    st.json(generation["report"])

        if execute_clicked:
            with st.spinner("正在启动 round_queue_runner.py --auto-loop --mode execute..."):
                result = trigger_runner("run_auto_loop")
            if result.get("blocked"):
                st.warning(f"runner 已在运行中，pid={result.get('pid')}。收到 Gate 反馈前会保持运行中。")
            elif result.get("succeeded") and result.get("background"):
                st.info("runner 已启动。这里只表示启动成功，不表示任务完成；收到 Codex 输出、observer、verification 和 Gate 结果前，状态会保持运行中。")
                if result.get("cleared_residue"):
                    st.caption("已清空上一轮 UI 运行残留：" + ", ".join(result.get("cleared_residue", [])))
            elif result.get("succeeded"):
                st.success("runner 已返回。最终结果以当前 Round 的 Gate / queue 状态为准。")
            else:
                st.error(f"执行启动失败，返回码：{result.get('returncode')}")
            with st.expander("执行输出", expanded=not result.get("succeeded")):
                st.code(result.get("stdout") or "（无标准输出）", language="text")
                if result.get("stderr"):
                    st.code(str(result.get("stderr")), language="text")

        c3, c4, c5 = st.columns(3)
        c3.metric("当前 Round ID", state["round_id"])
        c4.metric("当前状态", operation_status["label"])
        c5.metric("当前执行模式", state["execution_mode"] if state["execution_mode"] != "unknown" else "空闲")
        st.caption(f"反馈阶段：{operation_status['detail']}")


@st.fragment(run_every=3)
def render_progress_center(state: dict[str, Any]) -> None:
    if dashboard_should_auto_refresh(state):
        state = load_current_state()
    task_progress = task_progress_state(state)
    round_progress = round_group_progress_state(state)
    blueprint_position = blueprint_position_state(state)
    operation_status = current_operation_status(state)
    dashboard_rows = execution_dashboard_rows(state)
    dashboard_summary = execution_dashboard_summary(dashboard_rows)
    lifecycle_status = execution_lifecycle_status(state, dashboard_summary)

    st.markdown('<span id="progress-center" class="anchor-target"></span><div class="section-title">Dashboard 进度中心</div>', unsafe_allow_html=True)
    with st.expander("Dashboard", expanded=True):
        c1, c2, c3, c4 = st.columns([1.0, 1.2, 1.4, 1.0])
        with c1:
            st.markdown(
                f"""
                <div class="progress-card">
                  <div class="progress-title">Task 位置</div>
                  <div class="progress-main">{task_progress["label"]}</div>
                  <div class="progress-sub">完成度 {task_progress["percent"]}%</div>
                  <div class="progress-sub">{task_progress["detail"]}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.progress(task_progress["percent"])

        with c2:
            st.markdown(
                f"""
                <div class="progress-card">
                  <div class="progress-title">Round 组位置</div>
                  <div class="progress-main">{round_progress["label"]}</div>
                  <div class="progress-sub">{round_progress["detail"]}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with c3:
            st.markdown(
                f"""
                <div class="progress-card">
                  <div class="progress-title">蓝图位置</div>
                  <div class="progress-main">{blueprint_position["path"]}</div>
                  <div class="progress-sub">{blueprint_position["detail"]}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with c4:
            st.markdown(
                f"""
                <div class="progress-card">
                  <div class="progress-title">当前状态</div>
                  <div class="progress-main">{operation_status["label"]}</div>
                  <div class="progress-sub">{status_badge(operation_status["key"])}</div>
                  <div class="progress-sub">{operation_status["detail"]}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        st.divider()
        c5, c6, c7 = st.columns([1.0, 1.0, 2.0])
        c5.metric("流程收敛度", f"{dashboard_summary['resolved']} / {dashboard_summary['total']}")
        c6.metric("总体判定", dashboard_summary["overall"])
        c7.metric("当前卡点", f"{dashboard_summary['current_step']} · {dashboard_summary['current_status']}")
        active_run = state.get("active_run") if isinstance(state.get("active_run"), dict) else {}
        if active_run:
            st.caption(
                f"本次任务：{active_run.get('run_id', '-')} | started={active_run.get('started_at', '-')} | "
                f"finished={active_run.get('finished_at') or '-'}。点击开始执行会清空上一轮 UI 运行残留，只观察本次 round。"
            )
        st.html(render_lifecycle_banner_html(lifecycle_status))
        st.html(render_execution_stepper_html(dashboard_rows))
        st.progress(dashboard_summary["percent"])
        st.dataframe(
            dashboard_rows,
            use_container_width=True,
            hide_index=True,
            column_config={
                "环节": st.column_config.TextColumn("环节", width="medium"),
                "状态": st.column_config.TextColumn("状态", width="small"),
                "负责人": st.column_config.TextColumn("负责人", width="small"),
                "证据": st.column_config.TextColumn("证据", width="medium"),
                "说明": st.column_config.TextColumn("说明", width="large"),
            },
        )
        st.caption(f"当前说明：{dashboard_summary['current_detail']}")


def render_issue_process_panel(state: dict[str, Any]) -> None:
    issue = build_issue_process_state(state)
    human_label = "需要人工介入" if issue["needs_human"] else "暂不需要人工介入"
    human_status = "blocked" if issue["needs_human"] else "success"

    st.markdown('<span id="issue-process" class="anchor-target"></span><div class="section-title">问题处理过程</div>', unsafe_allow_html=True)
    with st.expander("错误处理", expanded=True):
        st.markdown(
            f"""
            <div class="summary-row">
              <div class="summary-label">1. 当前报错</div>
              <div class="summary-value">{issue["current_error"]}</div>
            </div>
            <div class="summary-row">
              <div class="summary-label">2. Gate 为什么失败 / 为什么放行</div>
              <div class="summary-value">
                Gate 状态：{status_label(issue["gate_status"])}；验证状态：{status_label(issue["verification_status"])}；原因：{issue["gate_failure_reason"]}
              </div>
            </div>
            <div class="summary-row">
              <div class="summary-label">3. ChatGPT / API 判断</div>
              <div class="summary-value">
                决策：{issue["api_decision"]}；置信度：{issue["api_confidence"]}；风险：{issue["api_risk_level"]}。<br/>
                判断理由：{issue["api_reason"]}
              </div>
            </div>
            <div class="summary-row">
              <div class="summary-label">4. 建议采取的动作</div>
              <div class="summary-value">
                {issue["api_recommended"]}<br/>
                需要文件：{issue["required_files"]}<br/>
                禁止动作：{issue["forbidden_actions"]}
              </div>
            </div>
            <div class="summary-row">
              <div class="summary-label">5. Workbench 最终采用动作</div>
              <div class="summary-value">{issue["applied_action"]}</div>
            </div>
            <div class="summary-row">
              <div class="summary-label">6. 人工介入判断</div>
              <div class="summary-value">{human_label} {status_badge(human_status)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.caption(f"证据来源：{issue['api_source']}；决策日志：{issue['api_log']}")


def render_git_checkpoint_panel(state: dict[str, Any]) -> None:
    git_state = build_git_checkpoint_state(state)
    st.markdown('<span id="git-checkpoint" class="anchor-target"></span><div class="section-title">Git 回退节点</div>', unsafe_allow_html=True)
    with st.expander("Git 节点", expanded=False):
        if not git_state["git_available"]:
            st.warning(f"当前环境无法直接检测 Git：{git_state['error']}")

        c1, c2, c3 = st.columns(3)
        c1.metric("当前 Git 分支", git_state["branch"])
        c2.metric("未提交修改", "有" if git_state["dirty"] else "无")
        c3.metric("Checkpoint 名称", git_state["checkpoint_name"])

        summary_row("当前修改概览", git_state["dirty_detail"])
        st.markdown("**一键复制命令**")
        st.code(git_state["commands"], language="bash")

        c4, c5 = st.columns(2)
        c4.button("预留：创建本地 checkpoint", disabled=True, use_container_width=True)
        c5.button("预留：推送到 GitHub", disabled=True, use_container_width=True)
        st.caption("本轮只提供回退节点说明与命令预留，不自动执行 git add、commit 或 push。")

        with st.expander("最近 5 条 Git 日志", expanded=False):
            st.code(git_state["last_log"], language="text")


def render_deployment_roadmap_panel() -> None:
    st.markdown('<div class="section-title">部署路线：本地优先，服务器与微信后置</div>', unsafe_allow_html=True)
    st.caption("本轮只展示规划，不接微信，不部署服务器，不修改执行链路。")
    columns = st.columns(4)
    for column, item in zip(columns, deployment_roadmap()):
        with column:
            st.markdown(
                f"""
                <div class="progress-card">
                  <div class="progress-title">{item["phase"]} · {item["status"]}</div>
                  <div class="progress-main">{item["title"]}</div>
                  <div class="progress-sub">{item["description"]}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    st.info("原则：先把本地执行、验证、Gate、Git 回退跑稳；再接 GitHub；最后考虑服务器和微信/OpenClaw 指挥入口。")


def render_project_overview() -> None:
    overview = load_project_overview()
    st.markdown('<div class="section-title">项目总览</div>', unsafe_allow_html=True)
    with st.expander("Project Overview", expanded=False):
        if not overview["progress_exists"]:
            st.info("尚未找到 PROJECT_PROGRESS.json。运行项目进度跟踪器或自动循环后，这里会显示项目进度。")
        if not overview["blueprint_exists"]:
            st.info("尚未找到 PROJECT_BLUEPRINT_STATUS.md。蓝图同步结果生成后会显示在这里。")

        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("项目阶段", overview["phase"])
        c2.metric("当前策略", overview["strategy"])
        c3.metric("总轮次", overview["total_rounds"])
        c4.metric("已验收", overview["accepted_rounds"])
        c5.metric("失败轮次", overview["failed_rounds"])

        c6, c7, c8, c9 = st.columns(4)
        c6.metric("已阻断轮次", overview["blocked_rounds"])
        c7.metric("就绪轮次", overview["ready_rounds"])
        c8.metric("总结数", overview["round_summaries_count"])
        c9.metric("置信度", overview["phase_confidence"])

        st.markdown(
            f"""
            <div class="summary-row">
              <div class="summary-label">当前重点</div>
              <div class="summary-value">{overview["focus"]}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        latest = overview["latest_round"]
        if latest:
            st.caption(
                "最近轮次："
                f"{latest.get('round_id', '-')} | {latest.get('status', '-')} | "
                f"{latest.get('task_id', '-')}"
            )
        capabilities = overview["completed_capabilities"]
        if capabilities:
            st.markdown("**已完成能力**")
            st.markdown("\n".join(f"- `{item}`" for item in capabilities))
        else:
            st.caption("尚未记录已完成能力。")

        with st.expander("蓝图状态", expanded=False):
            if overview["blueprint_text"]:
                st.markdown(overview["blueprint_text"])
            else:
                st.info("暂无蓝图状态。")


def render_project_selector() -> None:
    project = load_project_selector_state()
    st.markdown('<div class="section-title">项目空间</div>', unsafe_allow_html=True)
    if project["error"]:
        st.warning(f"项目上下文已回退：{project['error']}")
    c1, c2, c3 = st.columns(3)
    c1.metric("当前项目 ID", project["project_id"])
    c2.metric("工作空间模式", project["workspace_mode"])
    c3.metric("项目空间", "已存在" if project["project_workspace_exists"] else "回退模式")
    summary_row("项目根目录", project["project_root"])
    summary_row("项目运行目录", project["project_runtime"])
    summary_row("项目队列", project["project_queue"])
    st.caption("此面板只读。本轮不启用多项目切换。")


def render_control_buttons() -> None:
    st.markdown('<div class="section-title">执行控制</div>', unsafe_allow_html=True)
    st.caption("按钮只调用 scripts/round_queue_runner.py；UI 不直接修改队列状态。")
    c1, c2, c3, c4 = st.columns(4)
    actions = [
        (c1, "执行下一轮", "run_next"),
        (c2, "执行自动循环", "run_auto_loop"),
        (c3, "暂停", "pause"),
        (c4, "停止", "stop"),
    ]
    for column, label, action in actions:
        if column.button(label, key=f"control_{action}", use_container_width=True):
            with st.spinner(f"正在执行：{label}..."):
                result = trigger_runner(action)
            if result["succeeded"]:
                st.success(f"{label} 已完成")
            else:
                st.error(f"{label} 失败，返回码：{result['returncode']}")
            with st.expander("Runner 输出", expanded=not result["succeeded"]):
                st.code(result["stdout"] or "（无标准输出）", language="text")
                if result["stderr"]:
                    st.code(result["stderr"], language="text")


def render_evolution_timeline() -> None:
    st.markdown('<div class="section-title">演进时间线</div>', unsafe_allow_html=True)
    events = build_evolution_timeline(limit=18)
    if not events:
        st.info("尚未找到 ROUND_SUMMARY.md。")
        return
    for event in events:
        strategy = event.get("strategy", "unknown")
        action_type = event.get("action_type", "")
        status = event.get("status", "unknown")
        st.markdown(
            f"""
            <div class="pipeline-step {status_key(status)}">
              <strong>{event.get("round_id", "unknown")}</strong>
              {status_badge(status)}
              {status_badge(strategy)}
              <span class="small-note">{event.get("generated_at", "-")}</span><br/>
              <span class="summary-value">{event.get("description", "")}</span><br/>
              <span class="small-note">动作：{action_type or "-"} | 总结：{event.get("summary_path", "-")}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_decision_panel() -> None:
    decision_state = build_decision_panel_state()
    st.markdown('<span id="decision-panel" class="anchor-target"></span><div class="section-title">决策面板</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    c1.metric("策略来源", decision_state["source"])
    c2.metric("当前策略", decision_state["current_strategy"])
    c3.metric("下一轮类型", decision_state["next_round_type"])

    if decision_state["strategy_shift"]:
        st.warning(
            f"策略切换：{decision_state['previous_strategy']} -> {decision_state['current_strategy']}"
        )
    else:
        st.caption("未从优化信号中检测到策略切换。")

    summary_row("决策原因", decision_state["reason"] or "未记录原因")
    if decision_state["optimization_action"]:
        summary_row("优化动作", decision_state["optimization_action"])
        summary_row("优化原因", decision_state["optimization_reason"] or "-")
        if decision_state["new_strategy"]:
            summary_row("转向策略", decision_state["new_strategy"])
    if decision_state["decision"]:
        summary_row("决策引擎输出", decision_state["decision"].get("decision", "present"))
    else:
        st.caption("未找到 DECISION_RESULT.json；当前策略由阶段、进度和优化状态驱动。")

    with st.expander("决策来源", expanded=False):
        st.json(
            {
                "paths": decision_state["paths"],
                "strategy": decision_state["strategy"],
                "optimization": decision_state["optimization"],
                "decision": decision_state["decision"],
            }
        )


def render_performance_panel() -> None:
    performance = build_performance_panel_state()
    st.markdown('<div class="section-title">性能分析</div>', unsafe_allow_html=True)
    with st.expander("性能分析", expanded=False):
        if not performance["performance_exists"]:
            st.info("尚未找到 PERFORMANCE_REPORT.json。运行 performance_analyzer.py 后会显示性能分析。")
        c1, c2, c3 = st.columns(3)
        c1.metric("重复轮次比例", performance["repeated_round_ratio"])
        c2.metric("低价值轮次比例", performance["low_value_round_ratio"])
        c3.metric("已分析轮次", performance["analyzed_result_rounds"])

        c4, c5, c6 = st.columns(3)
        c4.metric("重复轮次数", performance["repeated_rounds_count"])
        c5.metric("低价值轮次数", performance["low_value_rounds_count"])
        c6.metric("优化是否生效", "是" if performance["optimization_applied"] else "否")

        summary_row("优化动作", performance["optimization_action"])
        summary_row("优化原因", performance["optimization_reason"] or "-")
        summary_row("当前策略", performance["current_strategy"])
        if performance["new_strategy"]:
            summary_row("新策略", performance["new_strategy"])

        if performance["efficiency_needs_attention"]:
            st.warning("性能分析显示存在重复或低价值执行。")
        else:
            st.success("未检测到明显重复或低价值执行信号。")

        if performance["recommendations"]:
            st.markdown("**优化建议**")
            st.markdown("\n".join(f"- `{item}`" for item in performance["recommendations"]))

        with st.expander("性能数据来源", expanded=False):
            st.json(performance["paths"])


def summary_row(label: str, value: Any, status: Any | None = None) -> None:
    badge = status_badge(status) if status is not None else ""
    st.markdown(
        f"""
        <div class="summary-row">
          <div class="summary-label">{label}</div>
          <div class="summary-value">{value} {badge}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_closed_loop_summary(state: dict[str, Any]) -> None:
    st.markdown('<div class="section-title">本地执行闭环摘要</div>', unsafe_allow_html=True)
    summary_row("轮次", state["round_id"])
    summary_row("队列状态", status_label(state["queue_status"]), state["queue_status"])
    summary_row("Runner 模式", state["runner_mode"])
    summary_row("执行模式", state["execution_mode"])
    summary_row("标记文件路径", state["marker_path"], "success" if state["marker_exists"] else "failed")
    summary_row("结果包路径", state["result_path"], "success" if state["result_exists"] else "failed")
    summary_row("验证结果", status_label(state["verification_status"]), state["verification_status"])
    summary_row("验收判定", status_label(state["gate_status"]), state["gate_status"])
    summary_row("自动推进结果", status_label(state["auto_status"]))


def render_queue(state: dict[str, Any]) -> None:
    st.markdown('<div class="section-title">轮次队列</div>', unsafe_allow_html=True)
    items = state["queue_items"]
    if not items:
        st.info("未找到 workbench_execution_queue/queue.json 中的 round。")
        return

    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in items:
        grouped[status_key(item.get("status"))].append(item)

    for status in ["ready", "running", "blocked", "accepted", "completed", "failed"]:
        rounds = grouped.get(status, [])
        st.markdown(status_badge(f"{status} {len(rounds)}"), unsafe_allow_html=True)
        for item in rounds:
            depends_on = item.get("depends_on") or []
            if isinstance(depends_on, list):
                dependency = ", ".join(depends_on) or "-"
            else:
                dependency = str(depends_on or "-")
            st.markdown(
                f"- `{round_id_of(item)}` {status_badge(item.get('status'))}  \n"
                f"  <span class='small-note'>依赖：{dependency} | 更新时间：{item.get('updated_at', '-')}</span>",
                unsafe_allow_html=True,
            )


def pipeline_statuses(state: dict[str, Any]) -> list[tuple[str, str, str]]:
    execution_status = "success" if state["execution_result"].get("returncode") == 0 else status_key(state["execution_result"].get("status"))
    if execution_status in {"local_safe_completed", "success"}:
        execution_status = "success"
    result_status = "success" if state["result"].get("declared_completion") else status_key(state["result"].get("status"))
    verification_status = "success" if state["verification_passed"] else status_key(state["verification_status"])
    return [
        ("1. 执行任务", execution_status, "local_safe_executor"),
        ("2. 验证任务", verification_status, "local_verification_generator"),
        ("3. 验收任务", status_key(state["gate_status"]), "round_queue_guard"),
    ]


def render_pipeline(state: dict[str, Any]) -> None:
    st.markdown('<div class="section-title">当前轮次流水线</div>', unsafe_allow_html=True)
    for title, status, source in pipeline_statuses(state):
        st.markdown(
            f"""
            <div class="pipeline-step {status}">
              <strong>{title}</strong><br/>
              {status_badge(status)}
              <span class="small-note">来源：{source}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_file(label: str, path: Path, empty: str | None = None) -> None:
    st.markdown(f"**{label}**")
    if not path.exists():
        st.info(empty or f"{rel(path)} 不存在。")
        return
    st.caption(f"{rel(path)} | 修改时间 {mtime(path)}")
    if path.suffix.lower() == ".json":
        st.json(read_json_safe(path, default={}))
    elif path.suffix.lower() == ".md":
        st.markdown(read_text_safe(path, limit=12000))
    else:
        st.code(read_text_safe(path, limit=12000))


def render_evidence(state: dict[str, Any]) -> None:
    st.markdown('<span id="evidence-panel" class="anchor-target"></span><div class="section-title">证据面板</div>', unsafe_allow_html=True)
    tab_context, tab_execution, tab_result, tab_changes, tab_verification, tab_gate = st.tabs(
        ["Codex 上下文", "执行状态", "结果包", "文件变化", "验证结果", "放行判断"]
    )

    round_id = state["round_id"]
    task_id = state["request"].get("task_id") or state["result"].get("task_id") or round_id

    with tab_context:
        render_file("CODEX_TASK_BRIEF.md", ITERATION_LOOP / "CODEX_TASK_BRIEF.md")

    with tab_execution:
        st.json(
            {
                "runner 模式": state["runner_mode"],
                "执行模式": state["execution_mode"],
                "dry_run": state["dry_run"],
                "标记文件路径": state["marker_path"],
                "标记文件存在": state["marker_exists"],
            }
        )
        st.divider()
        render_file("EXECUTION_REQUEST.json", ITERATION_LOOP / "EXECUTION_REQUEST.json")
        st.divider()
        render_file("EXECUTION_ENGINE_RESULT.json", ITERATION_LOOP / "EXECUTION_ENGINE_RESULT.json")
        st.divider()
        render_file("execution_engine_result.json", EXECUTION_ENGINE / str(task_id) / "execution_engine_result.json")

    with tab_result:
        render_file("RESULT.json", RESULTS / round_id / "RESULT.json")
        st.divider()
        render_file("PATCH_SUMMARY.md", RESULTS / round_id / "PATCH_SUMMARY.md")
        render_file("TEST_OUTPUT.md", RESULTS / round_id / "TEST_OUTPUT.md")
        render_file("CONCLUSION.md", RESULTS / round_id / "CONCLUSION.md")

    with tab_changes:
        render_file("LATEST_FILE_CHANGES.json", OBSERVER / "LATEST_FILE_CHANGES.json")
        st.divider()
        render_file("SCOPE_CHECK.json", ROOT / state.get("scope_check_path", rel(VERIFICATION / "SCOPE_CHECK.json")))

    with tab_verification:
        render_file("VERIFICATION_RESULT.json", ROOT / state.get("verification_path", rel(VERIFICATION / "VERIFICATION_RESULT.json")))
        st.divider()
        verification_md = Path(str(state.get("verification_path", rel(VERIFICATION / "VERIFICATION_RESULT.json")))).with_suffix(".md")
        render_file("VERIFICATION_RESULT.md", ROOT / verification_md)

    with tab_gate:
        render_file("GATE_DECISION.json", ROOT / state.get("gate_path", rel(VERIFICATION / "GATE_DECISION.json")))
        st.divider()
        render_file("NEXT_ALLOWED_ACTION.md", ITERATION_LOOP / "NEXT_ALLOWED_ACTION.md")
        st.divider()
        render_file("AUTO_ADVANCE_RESULT.json", ITERATION_LOOP / "AUTO_ADVANCE_RESULT.json")


def render_timeline(state: dict[str, Any]) -> None:
    st.markdown('<div class="section-title">动作时间线</div>', unsafe_allow_html=True)
    timeline_path = OBSERVER / "ACTION_TIMELINE.md"
    if timeline_path.exists():
        st.markdown(read_text_safe(timeline_path, limit=8000))
        return
    events = [
        ("已选择队列轮次", state["round_id"]),
        ("Runner 模式", state["runner_mode"]),
        ("执行模式", state["execution_mode"]),
        ("标记文件", state["marker_path"] if state["marker_exists"] else "缺失"),
        ("结果收集", state["result_path"] if state["result_exists"] else "缺失"),
        ("验证结果", state["verification_status"]),
        ("验收判定", state["gate_status"]),
        ("下一步允许动作", state["next_allowed_action"]),
    ]
    for index, (name, detail) in enumerate(events, start=1):
        st.markdown(f"{index}. **{name}**  \n   `{detail}`")


def main() -> None:
    st.set_page_config(page_title="Workbench 执行治理控制台", layout="wide")
    inject_css()
    state = load_current_state()

    render_header(state)
    render_engine_selector_panel()
    render_task_input_panel(state)
    focus_mode = render_focus_mode_toggle()
    if focus_mode:
        render_focus_mode(state)
        return
    render_top_anchor_nav()
    render_status_color_legend()
    render_progress_center(state)
    render_issue_process_panel(state)
    render_git_checkpoint_panel(state)
    render_deployment_roadmap_panel()
    render_project_selector()
    render_project_overview()
    render_control_buttons()
    st.divider()
    left, middle, right = st.columns([1.0, 1.25, 1.35], gap="medium")
    with left:
        render_queue(state)
    with middle:
        render_pipeline(state)
        render_closed_loop_summary(state)
        render_evolution_timeline()
    with right:
        render_decision_panel()
        render_performance_panel()
        render_evidence(state)

    st.divider()
    render_timeline(state)


if __name__ == "__main__":
    main()
