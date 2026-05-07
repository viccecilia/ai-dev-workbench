# -*- coding: utf-8 -*-
from __future__ import annotations

import sys
import importlib
from pathlib import Path
from datetime import datetime
from typing import Any

from scripts.flow_assertions import (
    assert_marketplace_visible,
    assert_order_pool_exists,
    assert_order_pool_status,
    assert_orders_exists,
)

# ===== 注入业务项目路径 =====
PROJECT_ROOT = Path(r"C:\PycharmProjects\pythonProject - 1\planfome")
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


def _load_business_symbols():
    """
    动态加载业务项目模块，避免跨项目静态 import 报红/失败。
    """
    try:
        order_code_repo = importlib.import_module("repo.order_code_repo")
        publish_page = importlib.import_module("portal_agency.publish_page")
        order_pool_repo = importlib.import_module("repo.order_pool_repo")
    except Exception as e:
        raise RuntimeError(f"业务模块导入失败: {e}")

    build_agency_order_code = getattr(order_code_repo, "build_agency_order_code", None)
    _insert_order_dynamic = getattr(publish_page, "_insert_order_dynamic", None)
    _publish_orders = getattr(publish_page, "_publish_orders", None)
    list_marketplace_orders = getattr(order_pool_repo, "list_marketplace_orders", None)

    return (
        build_agency_order_code,
        _insert_order_dynamic,
        _publish_orders,
        list_marketplace_orders,
    )


def _load_business_symbols():
    """
    动态加载业务项目模块，避免跨项目静态 import 报红/失败。
    """
    try:
        order_code_repo = importlib.import_module("repo.order_code_repo")
        publish_page = importlib.import_module("portal_agency.publish_page")
        order_pool_repo = importlib.import_module("repo.order_pool_repo")
    except Exception as e:
        raise RuntimeError(f"业务模块导入失败: {e}")

    build_agency_order_code = getattr(order_code_repo, "build_agency_order_code", None)
    _insert_order_dynamic = getattr(publish_page, "_insert_order_dynamic", None)
    _publish_orders = getattr(publish_page, "_publish_orders", None)
    list_marketplace_orders = getattr(order_pool_repo, "list_marketplace_orders", None)

    return (
        build_agency_order_code,
        _insert_order_dynamic,
        _publish_orders,
        list_marketplace_orders,
    )



def _safe_text(v: Any) -> str:
    return "" if v is None else str(v).strip()


def _build_test_row(company_abbr: str, service_date: str, start_time: str) -> dict:
    build_agency_order_code, _, _, _ = _load_business_symbols()

    if not callable(build_agency_order_code):
        raise RuntimeError("缺少 repo.order_code_repo.build_agency_order_code")

    order_code = build_agency_order_code(company_abbr, service_date, start_time)
    return {
        "订单号": order_code,
        "company_abbr": company_abbr,
        "服务类型": "接机",
        "服务日期": service_date,
        "出发时间": start_time,
        "预计结束时间": "12:00",
        "结束日期": service_date,
        "出发地": "KIX",
        "目的地": "大阪市内",
        "人数": 2,
        "行李": 2,
        "车型代码": "A",
        "语言": "中文",
        "订单摘要": "Workbench通路验证：旅行社发布到车公司大厅",
        "备注": "FLOW-001 publish_to_pool",
        "附件名": "",
        "起拍价": 12000,
        "一口价": 15000,
        "订单状态": "未发布",
    }


def _build_company(context: dict) -> dict:
    company_abbr = _safe_text(context.get("company_abbr"))
    company_name = _safe_text(context.get("company_name")) or f"{company_abbr or 'TEST'}旅行社"
    company_id = context.get("agency_company_id")
    if company_id in (None, "", 0):
        company_id = context.get("company_id")
    try:
        company_id = int(company_id or 1)
    except Exception:
        company_id = 1

    return {
        "company_abbr": company_abbr,
        "company_name": company_name,
        "agency_name": company_name,
        "company_id": company_id,
        "agency_id": company_id,
        "id": company_id,
    }


def _table_columns(conn, table_name: str) -> set[str]:
    cur = conn.cursor()
    try:
        cur.execute(f"PRAGMA table_info({table_name})")
        cols = set()
        for r in cur.fetchall():
            try:
                cols.add(str(r[1]))
            except Exception:
                pass
        return cols
    except Exception:
        return set()


def _cleanup_existing_test_order(conn, order_code: str):
    cur = conn.cursor()

    orders_cols = _table_columns(conn, "orders")
    pool_cols = _table_columns(conn, "order_pool")

    old_oids: list[int] = []

    # 先从 orders 找旧 oid
    try:
        order_where = []
        order_params = []
        for col in ("order_code", "publish_code", "order_id"):
            if col in orders_cols:
                order_where.append(f"{col}=?")
                order_params.append(order_code)

        if order_where and "oid" in orders_cols:
            cur.execute(
                f"SELECT oid FROM orders WHERE {' OR '.join(order_where)}",
                order_params,
            )
            rows = cur.fetchall() or []
            for r in rows:
                try:
                    old_oids.append(int(r[0] or 0))
                except Exception:
                    pass
    except Exception:
        pass

    # 删 order_pool
    try:
        pool_where = []
        pool_params = []
        for col in ("order_id", "publish_code"):
            if col in pool_cols:
                pool_where.append(f"{col}=?")
                pool_params.append(order_code)

        if pool_where:
            cur.execute(
                f"DELETE FROM order_pool WHERE {' OR '.join(pool_where)}",
                pool_params,
            )
    except Exception:
        pass

    if old_oids and "oid" in pool_cols:
        try:
            marks = ",".join(["?"] * len(old_oids))
            cur.execute(f"DELETE FROM order_pool WHERE oid IN ({marks})", old_oids)
        except Exception:
            pass

    # 删 orders
    try:
        order_where = []
        order_params = []
        for col in ("order_code", "publish_code", "order_id"):
            if col in orders_cols:
                order_where.append(f"{col}=?")
                order_params.append(order_code)

        if order_where:
            cur.execute(
                f"DELETE FROM orders WHERE {' OR '.join(order_where)}",
                order_params,
            )
    except Exception:
        pass

    if old_oids and "oid" in orders_cols:
        try:
            marks = ",".join(["?"] * len(old_oids))
            cur.execute(f"DELETE FROM orders WHERE oid IN ({marks})", old_oids)
        except Exception:
            pass

    conn.commit()


def run(conn, context: dict | None = None) -> dict:
    context = context or {}
    company_abbr = _safe_text(context.get("company_abbr"))
    if not company_abbr:
        raise ValueError("FLOW-001 缺少 company_abbr")

    service_date = _safe_text(context.get("service_date")) or datetime.now().strftime("%Y-%m-%d")
    start_time = _safe_text(context.get("start_time")) or "10:00"
    company = _build_company(context)
    build_agency_order_code, _insert_order_dynamic, _publish_orders, list_marketplace_orders = _load_business_symbols()

    result = {
        "flow_code": "FLOW-001",
        "flow_name": "publish_to_pool",
        "success": False,
        "order_code": "",
        "steps": [],
        "summary": "",
        "next_action": "",
        "artifacts": {},
    }

    if not callable(_insert_order_dynamic):
        result["summary"] = "缺少 portal_agency.publish_page._insert_order_dynamic"
        result["next_action"] = "检查旅行社建单入口是否可供测试调用"
        return result

    if not callable(_publish_orders):
        result["summary"] = "缺少 portal_agency.publish_page._publish_orders"
        result["next_action"] = "检查旅行社发布入池入口是否可供测试调用"
        return result

    row = _build_test_row(company_abbr, service_date, start_time)
    order_code = row["订单号"]
    result["order_code"] = order_code

    # 清理旧测试数据，避免重复跑时 order_code 唯一键冲突
    _cleanup_existing_test_order(conn, order_code)

    try:
        cur = conn.cursor()
        orders_cols = _table_columns(conn, "orders")
        where = []
        params = []
        for col in ("order_code", "publish_code", "order_id"):
            if col in orders_cols:
                where.append(f"{col}=?")
                params.append(order_code)

        left_count = -1
        if where:
            cur.execute(
                f"SELECT COUNT(*) FROM orders WHERE {' OR '.join(where)}",
                params,
            )
            row = cur.fetchone()
            left_count = int(row[0] or 0) if row else 0

        result["steps"].append({
            "name": "cleanup_existing_order",
            "ok": left_count == 0,
            "detail": f"cleanup后 orders 剩余 {left_count} 条",
        })
    except Exception as e:
        result["steps"].append({
            "name": "cleanup_existing_order",
            "ok": False,
            "detail": f"cleanup检查异常: {e}",
        })

    # Step 1: 建单
    try:
        oid = _insert_order_dynamic(conn, row)
        ok = bool(oid)
        result["steps"].append({
            "name": "create_order",
            "ok": ok,
            "detail": f"oid={oid}" if ok else "建单失败",
        })
        if not ok:
            result["summary"] = "旅行社建单失败"
            result["next_action"] = "检查 publish_page._insert_order_dynamic"
            return result
        result["artifacts"]["oid"] = int(oid)
    except Exception as e:
        result["steps"].append({
            "name": "create_order",
            "ok": False,
            "detail": f"异常: {e}",
        })
        result["summary"] = "旅行社建单异常"
        result["next_action"] = "检查 publish_page._insert_order_dynamic 和 orders 表结构"
        return result

    # Step 2: 发布入池
    try:
        published = _publish_orders(conn, [int(oid)], company=company)
        ok_pub = int(published or 0) >= 1
        result["steps"].append({
            "name": "publish_to_pool",
            "ok": ok_pub,
            "detail": f"published={published}",
        })
        if not ok_pub:
            result["summary"] = "订单未成功发布到订单池"
            result["next_action"] = "检查 publish_page._publish_orders 与 _upsert_order_pool"
            return result
    except Exception as e:
        result["steps"].append({
            "name": "publish_to_pool",
            "ok": False,
            "detail": f"异常: {e}",
        })
        result["summary"] = "发布入池异常"
        result["next_action"] = "检查 publish_page._publish_orders / _upsert_order_pool"
        return result

    # Step 3: 断言 orders
    ok1, detail1, orders_row = assert_orders_exists(conn, order_code)
    result["steps"].append({"name": "orders_exists", "ok": ok1, "detail": detail1})
    if orders_row:
        result["artifacts"]["orders_row"] = orders_row

    # Step 4: 断言 order_pool
    ok2, detail2, pool_row = assert_order_pool_exists(conn, order_code)
    result["steps"].append({"name": "order_pool_exists", "ok": ok2, "detail": detail2})
    if pool_row:
        result["artifacts"]["order_pool_row"] = pool_row

    # Step 5: 断言状态
    ok3, detail3, _ = assert_order_pool_status(
        conn,
        order_code,
        ["auction_open", "open", "待接单", "已发布待接单"],
    )
    result["steps"].append({"name": "order_pool_status", "ok": ok3, "detail": detail3})

    # Step 6: 断言车公司大厅数据源可见
    ok4, detail4, market_row = assert_marketplace_visible(conn, order_code, list_marketplace_orders)
    result["steps"].append({"name": "marketplace_visible", "ok": ok4, "detail": detail4})
    if market_row:
        result["artifacts"]["marketplace_row"] = market_row

    result["success"] = all(step["ok"] for step in result["steps"])

    if result["success"]:
        result["summary"] = "旅行社订单已成功进入 orders、order_pool，且车公司大厅数据源可见。"
        result["next_action"] = "可以继续验证 FLOW-002 接单进入我的订单。"
    else:
        result["summary"] = "publish_to_pool 链路未完全打通。"
        result["next_action"] = "优先检查 publish_page._publish_orders、_upsert_order_pool，以及 marketplace 状态过滤。"

    return result