
# -*- coding: utf-8 -*-
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

from scripts.project_scanner import scan_project

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "runtime" / "dev_console.db"
PROJECT_MAP_DIR = ROOT / "docs" / "project_map"

def _conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def _ensure_dirs():
    PROJECT_MAP_DIR.mkdir(parents=True, exist_ok=True)

def _write_md(filename: str, text: str) -> str:
    _ensure_dirs()
    path = PROJECT_MAP_DIR / filename
    path.write_text(text, encoding="utf-8")
    return str(path)

def _upsert_project_modules(cur, modules):
    for m in modules:
        cur.execute(
            '''
            INSERT INTO project_modules(
                module_code, module_name, module_type, file_path, summary,
                depends_on, used_tables, used_functions, entry_points, risk_notes,
                module_chain, related_pages, related_apis, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(module_code) DO UPDATE SET
                module_name=excluded.module_name,
                module_type=excluded.module_type,
                file_path=excluded.file_path,
                summary=excluded.summary,
                depends_on=excluded.depends_on,
                used_tables=excluded.used_tables,
                used_functions=excluded.used_functions,
                entry_points=excluded.entry_points,
                risk_notes=excluded.risk_notes,
                module_chain=excluded.module_chain,
                related_pages=excluded.related_pages,
                related_apis=excluded.related_apis,
                updated_at=CURRENT_TIMESTAMP
            ''',
            (
                m["module_code"], m["module_name"], m["module_type"], m["file_path"], m["summary"],
                m["depends_on"], m["used_tables"], m["used_functions"], m["entry_points"], m["risk_notes"],
                m["module_chain"], m["related_pages"], m["related_apis"],
            )
        )

def _upsert_project_tables(cur, tables):
    for t in tables:
        cur.execute(
            '''
            INSERT INTO project_tables(
                table_name, role_summary, key_fields, related_modules, upstream_tables,
                downstream_tables, current_risks, read_by_modules, write_by_modules, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(table_name) DO UPDATE SET
                role_summary=excluded.role_summary,
                key_fields=excluded.key_fields,
                related_modules=excluded.related_modules,
                upstream_tables=excluded.upstream_tables,
                downstream_tables=excluded.downstream_tables,
                current_risks=excluded.current_risks,
                read_by_modules=excluded.read_by_modules,
                write_by_modules=excluded.write_by_modules,
                updated_at=CURRENT_TIMESTAMP
            ''',
            (
                t["table_name"], t["role_summary"], t["key_fields"], t["related_modules"], t["upstream_tables"],
                t["downstream_tables"], t["current_risks"], t["read_by_modules"], t["write_by_modules"],
            )
        )

def _upsert_project_flows(cur, flows):
    for f in flows:
        cur.execute(
            '''
            INSERT INTO project_flows(
                flow_code, flow_name, start_module, steps_summary, related_tables, related_pages,
                current_status, known_gaps, module_chain, entry_conditions, exit_conditions,
                trigger_actions, affected_statuses, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(flow_code) DO UPDATE SET
                flow_name=excluded.flow_name,
                start_module=excluded.start_module,
                steps_summary=excluded.steps_summary,
                related_tables=excluded.related_tables,
                related_pages=excluded.related_pages,
                current_status=excluded.current_status,
                known_gaps=excluded.known_gaps,
                module_chain=excluded.module_chain,
                entry_conditions=excluded.entry_conditions,
                exit_conditions=excluded.exit_conditions,
                trigger_actions=excluded.trigger_actions,
                affected_statuses=excluded.affected_statuses,
                updated_at=CURRENT_TIMESTAMP
            ''',
            (
                f["flow_code"], f["flow_name"], f["start_module"], f["steps_summary"], f["related_tables"], f["related_pages"],
                f["current_status"], f["known_gaps"], f["module_chain"], f["entry_conditions"], f["exit_conditions"],
                f["trigger_actions"], f["affected_statuses"],
            )
        )

def _upsert_shared_components(cur, comps):
    for c in comps:
        cur.execute(
            '''
            INSERT INTO shared_components(
                component_code, component_name, component_type, summary, owner_module, used_by_modules,
                input_contract, output_contract, do_not_duplicate, reuse_rules, migration_notes,
                dependency_modules, related_tables, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(component_code) DO UPDATE SET
                component_name=excluded.component_name,
                component_type=excluded.component_type,
                summary=excluded.summary,
                owner_module=excluded.owner_module,
                used_by_modules=excluded.used_by_modules,
                input_contract=excluded.input_contract,
                output_contract=excluded.output_contract,
                do_not_duplicate=excluded.do_not_duplicate,
                reuse_rules=excluded.reuse_rules,
                migration_notes=excluded.migration_notes,
                dependency_modules=excluded.dependency_modules,
                related_tables=excluded.related_tables,
                updated_at=CURRENT_TIMESTAMP
            ''',
            (
                c["component_code"], c["component_name"], c["component_type"], c["summary"], c["owner_module"], c["used_by_modules"],
                c["input_contract"], c["output_contract"], c["do_not_duplicate"], c["reuse_rules"], c["migration_notes"],
                c["dependency_modules"], c["related_tables"],
            )
        )

def _build_project_overview(data: dict[str, Any]) -> str:
    modules = data["modules"]
    tables = data["tables"]
    comps = data["shared_components"]
    top_dirs = sorted({m["file_path"].split("/")[0] for m in modules if "/" in m["file_path"]})
    lines = ["# PROJECT_OVERVIEW", "", "## 项目识别结果", "", f"本底稿基于本地扫描生成，项目根目录：`{data['project_root']}`。", "", "已识别存在的核心目录：", ""]
    for d in top_dirs[:20]:
        lines.append(f"- `{d}/`")
    lines += ["", "## 当前项目性质", "", f"当前共识别 Python 模块 {len(modules)} 个，表候选 {len(tables)} 个，共享组件候选 {len(comps)} 个。", ""]
    return "\n".join(lines)

def _build_module_index(data):
    lines = ["# MODULE_INDEX", ""]
    for m in data["modules"][:120]:
        lines += [f"## {m['module_code']} | {m['module_name']}", f"- 类型: {m['module_type']}", f"- 路径: `{m['file_path']}`", f"- 摘要: {m['summary']}", f"- 风险: {m['risk_notes'] or '无'}", ""]
    return "\n".join(lines)

def _build_table_index(data):
    lines = ["# TABLE_INDEX", ""]
    for t in data["tables"]:
        lines += [f"## {t['table_name']}", f"- 摘要: {t['role_summary']}", f"- 相关模块: {t['related_modules']}", f"- 风险: {t['current_risks'] or '无'}", ""]
    return "\n".join(lines)

def _build_flow_index(data):
    lines = ["# FLOW_INDEX", ""]
    for f in data["flows"]:
        lines += [f"## {f['flow_code']} | {f['flow_name']}", f"- 起点: {f['start_module']}", f"- 步骤: {f['steps_summary']}", f"- 缺口: {f['known_gaps']}", ""]
    return "\n".join(lines)

def _build_shared_components(data):
    lines = ["# SHARED_COMPONENTS", ""]
    for c in data["shared_components"]:
        lines += [f"## {c['component_code']} | {c['component_name']}", f"- 类型: {c['component_type']}", f"- 摘要: {c['summary']}", f"- owner: `{c['owner_module']}`", ""]
    if len(lines) == 2:
        lines += ["暂无共享组件候选。", ""]
    return "\n".join(lines)

def _build_current_gaps(data):
    lines = ["# CURRENT_GAPS", ""]
    if any(t["table_name"] == "orders" for t in data["tables"]):
        lines += ["- `orders` 已被识别为主表候选，需继续确认主键口径与状态字段。", ""]
    if any("location" in c["component_name"] for c in data["shared_components"]):
        lines += ["- 已识别地点能力候选，建议收口为全局共享组件，禁止重复造轮子。", ""]
    if not data["flows"]:
        lines += ["- 订单主链路尚未自动推断完整，需要结合蓝图补全。", ""]
    return "\n".join(lines)

def _build_next_recommendation(data):
    lines = ["# NEXT_RECOMMENDATION", "", "只列当前最建议优先改动的 1~3 个局部模块，不给过大的全局方案。", ""]
    candidates = []
    for m in data["modules"]:
        fp = m["file_path"].lower()
        score = 0
        if "publish" in fp: score += 3
        if "dispatch" in fp: score += 3
        if "location" in fp: score += 2
        if "repo/" in fp or fp.startswith("repo/"): score += 1
        if m["used_tables"] != "[]": score += 1
        if score > 0:
            candidates.append((score, m))
    candidates.sort(key=lambda x: (-x[0], x[1]["file_path"]))
    for idx, (_, m) in enumerate(candidates[:3], start=1):
        lines += [f"## {idx}. {m['file_path']}", "", m["summary"], ""]
    if len(lines) <= 4:
        lines += ["暂无足够推荐项。", ""]
    return "\n".join(lines)

def build_project_explanation(project_root: str | Path) -> dict[str, Any]:
    data = scan_project(project_root)
    conn = _conn()
    try:
        cur = conn.cursor()
        _upsert_project_modules(cur, data["modules"])
        _upsert_project_tables(cur, data["tables"])
        _upsert_project_flows(cur, data["flows"])
        _upsert_shared_components(cur, data["shared_components"])
        conn.commit()
    finally:
        conn.close()

    outputs = {
        "PROJECT_OVERVIEW.md": _build_project_overview(data),
        "MODULE_INDEX.md": _build_module_index(data),
        "TABLE_INDEX.md": _build_table_index(data),
        "FLOW_INDEX.md": _build_flow_index(data),
        "SHARED_COMPONENTS.md": _build_shared_components(data),
        "CURRENT_GAPS.md": _build_current_gaps(data),
        "NEXT_RECOMMENDATION.md": _build_next_recommendation(data),
    }
    written = {name: _write_md(name, content) for name, content in outputs.items()}
    return {
        "project_root": data["project_root"],
        "modules_count": len(data["modules"]),
        "tables_count": len(data["tables"]),
        "flows_count": len(data["flows"]),
        "shared_components_count": len(data["shared_components"]),
        "written_files": written,
    }

if __name__ == "__main__":
    import argparse, pprint
    parser = argparse.ArgumentParser()
    parser.add_argument("project_root")
    args = parser.parse_args()
    pprint.pp(build_project_explanation(args.project_root))
