# -*- coding: utf-8 -*-
from __future__ import annotations

from typing import Any

from scripts.flow_assertions import (
    assert_dispatch_assignment_exists,
    assert_execution_event_exists,
)

from flow_tests.accept_to_my_orders import run as run_accept_to_my_orders

try:
    from repo.dispatch_assignment_repo import assign_order_driver_vehicle, list_dispatch_candidates
except Exception:
    try:
        from repo.dispatch_assignment_repo_fix import assign_order_driver_vehicle, list_dispatch_candidates
    except Exception:
        assign_order_driver_vehicle = None
        list_dispatch_candidates = None


def _safe_int(v: Any) -> int:
    try:
        return int(v or 0)
    except Exception:
        return 0


def run(conn, context: dict | None = None) -> dict:
    context = context or {}
    carrier_id = _safe_int(context.get("carrier_id"))
    driver_ref = str(context.get("driver_ref") or "").strip()
    vehicle_ref = str(context.get("vehicle_ref") or "").strip()

    if not carrier_id:
        raise ValueError("FLOW-003 缺少 carrier_id")
    if not driver_ref or not vehicle_ref:
        raise ValueError("FLOW-003 缺少 driver_ref 或 vehicle_ref")

    result = {
        "flow_code": "FLOW-003",
        "flow_name": "assign_to_dispatch",
        "success": False,
        "order_code": "",
        "steps": [],
        "summary": "",
        "next_action": "",
        "artifacts": {},
    }

    base = run_accept_to_my_orders(conn, context=context)
    result["steps"].extend(base.get("steps", []))
    result["artifacts"].update(base.get("artifacts", {}))
    result["order_code"] = base.get("order_code", "")

    if not base.get("success"):
        result["summary"] = "前置链路 FLOW-002 未通过，无法继续派车验证。"
        result["next_action"] = "先修通接单链。"
        return result

    if not callable(list_dispatch_candidates) or not callable(assign_order_driver_vehicle):
        result["steps"].append({
            "name": "dispatch_repo_ready",
            "ok": False,
            "detail": "缺少 dispatch_assignment_repo 的核心函数",
        })
        result["summary"] = "缺少调度仓库能力"
        result["next_action"] = "补齐 list_dispatch_candidates / assign_order_driver_vehicle"
        return result

    order_code = result["order_code"]

    try:
        candidates = list_dispatch_candidates(
            conn=conn,
            carrier_id=carrier_id,
            keyword=order_code,
            limit=50,
        ) or []
        matched = None
        for row in candidates:
            token = str(row.get("order_id") or row.get("publish_code") or row.get("order_code") or "").strip()
            if token == order_code:
                matched = row
                break

        result["steps"].append({
            "name": "dispatch_candidate_visible",
            "ok": matched is not None,
            "detail": "调度中心可见" if matched else f"调度中心未查到 {order_code}",
        })

        if not matched:
            result["summary"] = "订单未进入调度候选列表"
            result["next_action"] = "检查 accepted 状态是否被 list_dispatch_candidates 正确识别。"
            return result

        result["artifacts"]["dispatch_candidate"] = matched
        pool_id = matched.get("pool_id")
    except Exception as e:
        result["steps"].append({
            "name": "dispatch_candidate_visible",
            "ok": False,
            "detail": f"异常: {e}",
        })
        result["summary"] = "读取调度候选异常"
        result["next_action"] = "检查 list_dispatch_candidates"
        return result

    try:
        ok_assign = assign_order_driver_vehicle(
            conn=conn,
            carrier_id=carrier_id,
            order_id=order_code,
            pool_id=pool_id,
            driver_ref=driver_ref,
            vehicle_ref=vehicle_ref,
            operator_user=str(context.get("operator_user") or "flow_tester"),
        )
        result["steps"].append({
            "name": "assign_driver_vehicle",
            "ok": bool(ok_assign),
            "detail": f"派车结果={ok_assign}",
        })
    except Exception as e:
        result["steps"].append({
            "name": "assign_driver_vehicle",
            "ok": False,
            "detail": f"异常: {e}",
        })
        result["summary"] = "派车执行异常"
        result["next_action"] = "检查 assign_order_driver_vehicle 参数与仓库逻辑"
        return result

    oid = result["artifacts"].get("oid")
    ok2, detail2, row2 = assert_dispatch_assignment_exists(conn, oid=oid, order_code=order_code)
    result["steps"].append({"name": "dispatch_assignment_written", "ok": ok2, "detail": detail2})
    if row2:
        result["artifacts"]["dispatch_assignment_row"] = row2

    if oid:
        ok3, detail3, event_row = assert_execution_event_exists(conn, int(oid), event_type="assign")
        result["steps"].append({"name": "execution_event_written", "ok": ok3, "detail": detail3})
        if event_row:
            result["artifacts"]["execution_event_row"] = event_row

    result["success"] = all(step["ok"] for step in result["steps"])

    if result["success"]:
        result["summary"] = "派车成功，dispatch_assignments 与执行事件已写入。"
        result["next_action"] = "可以继续扩展司机执行链验证。"
    else:
        result["summary"] = "assign_to_dispatch 链路未完全打通。"
        result["next_action"] = "优先检查 dispatch_assignment_repo 对 order_pool / orders / events 的写入。"

    return result