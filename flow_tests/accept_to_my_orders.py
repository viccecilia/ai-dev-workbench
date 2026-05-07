# -*- coding: utf-8 -*-
from __future__ import annotations

from typing import Any

from scripts.flow_assertions import (
    assert_carrier_order_visible,
    assert_order_pool_status,
)

from flow_tests.publish_to_pool import run as run_publish_to_pool

try:
    from repo.order_pool_repo import accept_order_at_current_price, list_carrier_orders
except Exception:
    accept_order_at_current_price = None
    list_carrier_orders = None


def _safe_int(v: Any) -> int:
    try:
        return int(v or 0)
    except Exception:
        return 0


def run(conn, context: dict | None = None) -> dict:
    context = context or {}
    carrier_id = _safe_int(context.get("carrier_id"))
    if not carrier_id:
        raise ValueError("FLOW-002 缺少 carrier_id")

    result = {
        "flow_code": "FLOW-002",
        "flow_name": "accept_to_my_orders",
        "success": False,
        "order_code": "",
        "steps": [],
        "summary": "",
        "next_action": "",
        "artifacts": {},
    }

    base = run_publish_to_pool(conn, context=context)
    result["steps"].extend(base.get("steps", []))
    result["artifacts"].update(base.get("artifacts", {}))
    result["order_code"] = base.get("order_code", "")

    if not base.get("success"):
        result["summary"] = "前置链路 FLOW-001 未通过，无法继续接单验证。"
        result["next_action"] = "先修通 publish_to_pool。"
        return result

    if not callable(accept_order_at_current_price):
        result["steps"].append({
            "name": "accept_order",
            "ok": False,
            "detail": "缺少 repo.order_pool_repo.accept_order_at_current_price",
        })
        result["summary"] = "缺少接单函数"
        result["next_action"] = "补齐 repo.order_pool_repo.accept_order_at_current_price"
        return result

    order_code = result["order_code"]
    try:
        ok_accept = accept_order_at_current_price(
            conn=conn,
            carrier_id=carrier_id,
            carrier_name=str(context.get("carrier_name") or "测试车公司"),
            order_id=order_code,
        )
        result["steps"].append({
            "name": "accept_order",
            "ok": bool(ok_accept),
            "detail": f"接单结果={ok_accept}",
        })
    except Exception as e:
        result["steps"].append({
            "name": "accept_order",
            "ok": False,
            "detail": f"异常: {e}",
        })
        result["summary"] = "接单执行异常"
        result["next_action"] = "检查 repo.order_pool_repo.accept_order_at_current_price 参数与逻辑"
        return result

    ok2, detail2, pool_row = assert_order_pool_status(conn, order_code, ["accepted", "已接单"])
    result["steps"].append({"name": "order_pool_accepted", "ok": ok2, "detail": detail2})
    if pool_row:
        result["artifacts"]["accepted_pool_row"] = pool_row

    ok3, detail3, my_row = assert_carrier_order_visible(conn, carrier_id, order_code, list_carrier_orders)
    result["steps"].append({"name": "carrier_my_orders_visible", "ok": ok3, "detail": detail3})
    if my_row:
        result["artifacts"]["carrier_order_row"] = my_row

    result["success"] = all(step["ok"] for step in result["steps"])

    if result["success"]:
        result["summary"] = "车公司接单成功，订单已进入我的订单数据源。"
        result["next_action"] = "可以继续验证 FLOW-003 派车链。"
    else:
        result["summary"] = "accept_to_my_orders 链路未完全打通。"
        result["next_action"] = "优先检查接单后状态写回、winner_carrier 归属、list_carrier_orders 查询条件。"

    return result