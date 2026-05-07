# -*- coding: utf-8 -*-
from __future__ import annotations

from pathlib import Path

from scripts.flow_report_service import write_flow_report


_FLOW_MAP = {
    "FLOW-001": "flow_tests.publish_to_pool",
    "FLOW-002": "flow_tests.accept_to_my_orders",
    "FLOW-003": "flow_tests.assign_to_dispatch",
}


def run_flow_test(conn, flow_code: str, context: dict | None = None, project_root: str | Path = ".") -> dict:
    flow_code = str(flow_code or "").strip().upper()
    if flow_code not in _FLOW_MAP:
        return {
            "flow_code": flow_code,
            "flow_name": "",
            "success": False,
            "steps": [],
            "summary": f"未知 flow_code: {flow_code}",
            "next_action": "检查任务配置中的 flow_code",
            "artifacts": {},
        }

    module_name = _FLOW_MAP[flow_code]
    try:
        mod = __import__(module_name, fromlist=["run"])
        run = getattr(mod, "run")
    except Exception as e:
        return {
            "flow_code": flow_code,
            "flow_name": "",
            "success": False,
            "steps": [],
            "summary": f"加载 flow 模块失败: {e}",
            "next_action": f"检查 {module_name}",
            "artifacts": {},
        }

    try:
        result = run(conn, context=context or {})
    except Exception as e:
        result = {
            "flow_code": flow_code,
            "flow_name": module_name.split(".")[-1],
            "success": False,
            "steps": [],
            "summary": f"运行 flow 测试异常: {e}",
            "next_action": "检查 flow 脚本内部实现",
            "artifacts": {},
        }

    try:
        report_path = write_flow_report(project_root, result)
        result.setdefault("artifacts", {})
        result["artifacts"]["report_path"] = report_path
    except Exception as e:
        result.setdefault("artifacts", {})
        result["artifacts"]["report_error"] = str(e)

    return result