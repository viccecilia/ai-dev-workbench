
# -*- coding: utf-8 -*-
from __future__ import annotations

import ast
import json
import re
from pathlib import Path
from typing import Any

DEFAULT_IGNORE_DIRS = {
    ".git", ".idea", ".vscode", ".venv", "venv", "__pycache__", "node_modules",
    "dist", "build", "archive", "snapshots", "plus_sync", "runtime"
}

TABLE_PATTERNS = [
    "orders", "order_pool", "dispatch_assignments", "order_execution_events",
    "drivers", "vehicles", "carrier_settlements", "locations",
]

MODULE_TYPE_RULES = [
    ("repo", "repo"), ("service", "service"), ("model", "model"),
    ("schema", "schema"), ("page", "page"), ("portal", "page"),
    ("ui", "page"), ("script", "script"),
]

def _should_skip(path: Path) -> bool:
    return any(part in DEFAULT_IGNORE_DIRS for part in path.parts)

def _module_type_from_path(path: Path) -> str:
    s = str(path).lower()
    for key, value in MODULE_TYPE_RULES:
        if key in s:
            return value
    return "python"

def _safe_read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return ""

def _extract_imports(tree: ast.AST) -> list[str]:
    imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.append(node.module)
    return sorted(set(imports))

def _extract_functions(tree: ast.AST) -> list[str]:
    names = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            names.append(node.name)
    return sorted(set(names))

def _extract_classes(tree: ast.AST) -> list[str]:
    names = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            names.append(node.name)
    return sorted(set(names))

def _extract_entry_points(text: str, functions: list[str]) -> list[str]:
    entries = []
    lowered = text.lower()
    if "streamlit" in lowered or "st." in lowered:
        entries.append("streamlit_page")
    if "if __name__ == \"__main__\"" in text or "if __name__ == '__main__'" in text:
        entries.append("__main__")
    for fn in functions:
        if fn.startswith("render_") or fn.startswith("run_") or fn == "main":
            entries.append(fn)
    return sorted(set(entries))

def _extract_used_tables(text: str) -> list[str]:
    found = set()
    lowered = text.lower()
    for table in TABLE_PATTERNS:
        if table.lower() in lowered:
            found.add(table)
    sql_hits = re.findall(r"\bfrom\s+([a-zA-Z_][a-zA-Z0-9_]*)|\bjoin\s+([a-zA-Z_][a-zA-Z0-9_]*)", lowered)
    for a, b in sql_hits:
        candidate = a or b
        if candidate:
            found.add(candidate)
    return sorted(found)

def _extract_risk_notes(text: str, used_tables: list[str]) -> str:
    notes = []
    lowered = text.lower()
    if "todo" in lowered:
        notes.append("文件中包含 TODO")
    if "fixme" in lowered:
        notes.append("文件中包含 FIXME")
    if "order_code" in text and "orders" in used_tables:
        notes.append("可能涉及订单编号与主键口径")
    if "dispatch_assignments" in used_tables and "orders" in used_tables:
        notes.append("涉及派车主链路")
    if "locations" in lowered:
        notes.append("涉及全局地点能力")
    return "；".join(notes)

def scan_project(project_root: str | Path) -> dict[str, Any]:
    root = Path(project_root).expanduser().resolve()
    if not root.exists():
        raise FileNotFoundError(f"项目根目录不存在：{root}")

    modules = []
    tables_index = {}
    shared_candidates = {}

    for path in root.rglob("*.py"):
        if _should_skip(path):
            continue
        rel = path.relative_to(root)
        text = _safe_read(path)
        if not text.strip():
            continue
        try:
            tree = ast.parse(text)
        except SyntaxError:
            tree = ast.parse("")
        imports = _extract_imports(tree)
        functions = _extract_functions(tree)
        classes = _extract_classes(tree)
        used_tables = _extract_used_tables(text)
        entry_points = _extract_entry_points(text, functions)

        module_code = "MOD-" + str(len(modules) + 1).zfill(4)
        modules.append({
            "module_code": module_code,
            "module_name": path.stem,
            "module_type": _module_type_from_path(rel),
            "file_path": str(rel).replace("\\", "/"),
            "summary": f"模块 {rel.name}，类型 {_module_type_from_path(rel)}；函数 {len(functions)} 个；使用表 {', '.join(used_tables) if used_tables else '无明显表引用'}。",
            "depends_on": json.dumps(imports, ensure_ascii=False),
            "used_tables": json.dumps(used_tables, ensure_ascii=False),
            "used_functions": json.dumps(functions, ensure_ascii=False),
            "entry_points": json.dumps(entry_points, ensure_ascii=False),
            "risk_notes": _extract_risk_notes(text, used_tables),
            "module_chain": json.dumps(classes, ensure_ascii=False),
            "related_pages": json.dumps([str(rel).replace("\\", "/")] if _module_type_from_path(rel) == "page" else [], ensure_ascii=False),
            "related_apis": json.dumps([], ensure_ascii=False),
        })

        for table in used_tables:
            item = tables_index.setdefault(table, {
                "table_name": table,
                "related_modules": set(),
                "read_by_modules": set(),
                "write_by_modules": set(),
            })
            item["related_modules"].add(path.stem)
            item["read_by_modules"].add(path.stem)
            if any(k in text.lower() for k in ["insert", "update", "delete"]):
                item["write_by_modules"].add(path.stem)

        lowered = text.lower()
        for keyword in ("location", "locations", "status_dict", "event_type", "timeutils", "time_utils"):
            if keyword in lowered:
                comp = shared_candidates.setdefault(keyword, {
                    "component_name": keyword,
                    "used_by_modules": set(),
                    "dependency_modules": set(),
                    "related_tables": set(),
                    "owner_module": str(rel).replace("\\", "/"),
                })
                comp["used_by_modules"].add(path.stem)
                comp["dependency_modules"].update(imports)
                comp["related_tables"].update(used_tables)

    tables = []
    for table_name, item in sorted(tables_index.items()):
        tables.append({
            "table_name": table_name,
            "role_summary": f"{table_name} 被 {len(item['related_modules'])} 个模块引用。",
            "key_fields": "",
            "related_modules": json.dumps(sorted(item["related_modules"]), ensure_ascii=False),
            "upstream_tables": json.dumps([], ensure_ascii=False),
            "downstream_tables": json.dumps([], ensure_ascii=False),
            "current_risks": "",
            "read_by_modules": json.dumps(sorted(item["read_by_modules"]), ensure_ascii=False),
            "write_by_modules": json.dumps(sorted(item["write_by_modules"]), ensure_ascii=False),
        })

    flows = []
    if any(t["table_name"] == "orders" for t in tables):
        flows.append({
            "flow_code": "FLOW-001",
            "flow_name": "订单主链路",
            "start_module": "agency_publish_page",
            "steps_summary": "创建订单 -> 发布 -> 接单 -> 派车 -> 司机执行 -> 完成 -> 结算",
            "related_tables": json.dumps(["orders", "order_pool", "dispatch_assignments", "order_execution_events"], ensure_ascii=False),
            "related_pages": json.dumps(["portal_agency", "portal_carrier", "portal_driver", "portal_platform"], ensure_ascii=False),
            "current_status": "partial",
            "known_gaps": "需进一步结合真实项目与 docs/project_map 汇总确认",
            "module_chain": json.dumps(["portal_agency", "repo", "dispatch", "driver"], ensure_ascii=False),
            "entry_conditions": "具备订单创建入口",
            "exit_conditions": "完成并进入结算",
            "trigger_actions": "发布/接单/派车/司机上报",
            "affected_statuses": json.dumps(["draft", "published", "accepted", "assigned", "completed"], ensure_ascii=False),
        })

    shared_components = []
    for i, (name, comp) in enumerate(sorted(shared_candidates.items()), start=1):
        shared_components.append({
            "component_code": f"SHARED-CAND-{str(i).zfill(3)}",
            "component_name": comp["component_name"],
            "component_type": "shared_candidate",
            "summary": f"候选共享组件：{name}",
            "owner_module": comp["owner_module"],
            "used_by_modules": json.dumps(sorted(comp["used_by_modules"]), ensure_ascii=False),
            "input_contract": "",
            "output_contract": "",
            "do_not_duplicate": 1,
            "reuse_rules": "建议统一为共享组件复用",
            "migration_notes": "",
            "dependency_modules": json.dumps(sorted(comp["dependency_modules"]), ensure_ascii=False),
            "related_tables": json.dumps(sorted(comp["related_tables"]), ensure_ascii=False),
        })

    return {"project_root": str(root), "modules": modules, "tables": tables, "flows": flows, "shared_components": shared_components}

if __name__ == "__main__":
    import argparse, pprint
    parser = argparse.ArgumentParser()
    parser.add_argument("project_root")
    args = parser.parse_args()
    pprint.pp(scan_project(args.project_root))
