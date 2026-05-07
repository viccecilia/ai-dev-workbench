# -*- coding: utf-8 -*-
from __future__ import annotations

import sqlite3
from typing import Any, Iterable


def _fetchone_dict(cur: sqlite3.Cursor) -> dict | None:
    row = cur.fetchone()
    if row is None:
        return None
    try:
        return dict(row)
    except Exception:
        cols = [d[0] for d in (cur.description or [])]
        try:
            return dict(zip(cols, row))
        except Exception:
            return None


def _fetchall_dicts(cur: sqlite3.Cursor) -> list[dict]:
    rows = cur.fetchall()
    out: list[dict] = []
    cols = [d[0] for d in (cur.description or [])]
    for r in rows:
        try:
            out.append(dict(r))
        except Exception:
            try:
                out.append(dict(zip(cols, r)))
            except Exception:
                out.append({})
    return out


def _table_columns(conn: sqlite3.Connection, table: str) -> set[str]:
    cur = conn.cursor()
    try:
        cur.execute(f"PRAGMA table_info({table})")
        return {str(r[1]) for r in cur.fetchall()}
    except Exception:
        return set()


def _has_table(conn: sqlite3.Connection, table: str) -> bool:
    cur = conn.cursor()
    cur.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
        (table,),
    )
    return cur.fetchone() is not None


def _safe_text(v: Any) -> str:
    return "" if v is None else str(v).strip()


def _normalize_status(value: Any) -> str:
    return _safe_text(value).lower()


def assert_orders_exists(
    conn: sqlite3.Connection,
    order_code: str,
) -> tuple[bool, str, dict | None]:
    if not _has_table(conn, "orders"):
        return False, "缺少 orders 表", None

    cols = _table_columns(conn, "orders")
    cur = conn.cursor()

    parts: list[str] = []
    params: list[Any] = []
    for col in ("order_code", "publish_code", "order_id"):
        if col in cols:
            parts.append(f"{col}=?")
            params.append(order_code)

    if not parts:
        return False, "orders 表缺少 order_code/publish_code/order_id 字段", None

    cur.execute(f"SELECT * FROM orders WHERE {' OR '.join(parts)} LIMIT 1", params)
    row = _fetchone_dict(cur)
    if not row:
        return False, f"orders 中未找到订单 {order_code}", None
    return True, "orders 已找到该订单", row


def assert_order_pool_exists(
    conn: sqlite3.Connection,
    order_code: str,
) -> tuple[bool, str, dict | None]:
    if not _has_table(conn, "order_pool"):
        return False, "缺少 order_pool 表", None

    cols = _table_columns(conn, "order_pool")
    cur = conn.cursor()

    parts: list[str] = []
    params: list[Any] = []
    for col in ("publish_code", "order_id"):
        if col in cols:
            parts.append(f"{col}=?")
            params.append(order_code)

    if not parts:
        return False, "order_pool 表缺少 publish_code/order_id 字段", None

    cur.execute(f"SELECT * FROM order_pool WHERE {' OR '.join(parts)} LIMIT 1", params)
    row = _fetchone_dict(cur)
    if not row:
        return False, f"order_pool 中未找到订单 {order_code}", None
    return True, "order_pool 已找到该订单", row


def assert_order_pool_status(
    conn: sqlite3.Connection,
    order_code: str,
    expected_statuses: Iterable[str],
) -> tuple[bool, str, dict | None]:
    ok, msg, row = assert_order_pool_exists(conn, order_code)
    if not ok or not row:
        return ok, msg, row

    actual = _normalize_status(row.get("pool_status") or row.get("status"))
    expected = {_normalize_status(x) for x in expected_statuses if _safe_text(x)}

    if actual in expected:
        return True, f"order_pool 状态正确：{actual}", row
    return False, f"order_pool 状态不符，当前={actual}，期望={sorted(expected)}", row


def assert_marketplace_visible(
    conn: sqlite3.Connection,
    order_code: str,
    list_marketplace_orders_func,
) -> tuple[bool, str, dict | None]:
    if not callable(list_marketplace_orders_func):
        return False, "list_marketplace_orders 不可调用", None

    try:
        rows = list_marketplace_orders_func(
            conn=conn,
            keyword=order_code,
            service_date=None,
            order_type=None,
            status=None,
            sort_by="created_desc",
            only_buy_now=False,
            limit=200,
        )
    except TypeError:
        try:
            rows = list_marketplace_orders_func(conn=conn, keyword=order_code, limit=200)
        except Exception as e:
            return False, f"调用 list_marketplace_orders 失败: {e}", None
    except Exception as e:
        return False, f"调用 list_marketplace_orders 失败: {e}", None

    rows = rows or []
    for row in rows:
        token = _safe_text(row.get("order_id") or row.get("publish_code") or row.get("order_code"))
        if token == order_code:
            return True, "车公司 marketplace 数据源已可见", row

    return False, f"车公司 marketplace 数据源未查到订单 {order_code}", None


def assert_carrier_order_visible(
    conn: sqlite3.Connection,
    carrier_id: int,
    order_code: str,
    list_carrier_orders_func,
) -> tuple[bool, str, dict | None]:
    if not callable(list_carrier_orders_func):
        return False, "list_carrier_orders 不可调用", None

    try:
        rows = list_carrier_orders_func(
            conn=conn,
            carrier_id=carrier_id,
            keyword=order_code,
            service_date=None,
            status=None,
            limit=200,
        )
    except TypeError:
        try:
            rows = list_carrier_orders_func(conn=conn, carrier_id=carrier_id, keyword=order_code, limit=200)
        except Exception as e:
            return False, f"调用 list_carrier_orders 失败: {e}", None
    except Exception as e:
        return False, f"调用 list_carrier_orders 失败: {e}", None

    rows = rows or []
    for row in rows:
        token = _safe_text(row.get("order_id") or row.get("publish_code") or row.get("order_code"))
        if token == order_code:
            return True, "车公司我的订单数据源已可见", row

    return False, f"车公司我的订单未查到订单 {order_code}", None


def assert_dispatch_assignment_exists(
    conn: sqlite3.Connection,
    oid: int | None = None,
    order_code: str | None = None,
) -> tuple[bool, str, dict | None]:
    if not _has_table(conn, "dispatch_assignments"):
        return False, "缺少 dispatch_assignments 表", None

    cols = _table_columns(conn, "dispatch_assignments")
    cur = conn.cursor()

    if oid and "oid" in cols:
        cur.execute("SELECT * FROM dispatch_assignments WHERE oid=? ORDER BY assign_id DESC LIMIT 1", (int(oid),))
        row = _fetchone_dict(cur)
        if row:
            return True, "dispatch_assignments 已写入", row

    if order_code and _has_table(conn, "orders"):
        order_cols = _table_columns(conn, "orders")
        parts: list[str] = []
        params: list[Any] = []
        for col in ("order_code", "publish_code", "order_id"):
            if col in order_cols:
                parts.append(f"{col}=?")
                params.append(order_code)
        if parts:
            cur.execute(f"SELECT oid FROM orders WHERE {' OR '.join(parts)} LIMIT 1", params)
            order_row = _fetchone_dict(cur)
            if order_row and "oid" in cols:
                cur.execute(
                    "SELECT * FROM dispatch_assignments WHERE oid=? ORDER BY assign_id DESC LIMIT 1",
                    (int(order_row["oid"]),),
                )
                row = _fetchone_dict(cur)
                if row:
                    return True, "dispatch_assignments 已写入", row

    return False, "dispatch_assignments 未找到对应记录", None


def assert_execution_event_exists(
    conn: sqlite3.Connection,
    oid: int,
    event_type: str | None = None,
) -> tuple[bool, str, dict | None]:
    if not _has_table(conn, "order_execution_events"):
        return False, "缺少 order_execution_events 表", None

    cols = _table_columns(conn, "order_execution_events")
    cur = conn.cursor()

    where = []
    params: list[Any] = []

    if "order_id" in cols:
        where.append("order_id=?")
        params.append(int(oid))
    elif "oid" in cols:
        where.append("oid=?")
        params.append(int(oid))
    else:
        return False, "order_execution_events 缺少 order_id/oid 字段", None

    if event_type and "event_type" in cols:
        where.append("event_type=?")
        params.append(event_type)

    sql = f"SELECT * FROM order_execution_events WHERE {' AND '.join(where)} ORDER BY rowid DESC LIMIT 1"
    cur.execute(sql, params)
    row = _fetchone_dict(cur)
    if not row:
        return False, f"order_execution_events 未找到事件 type={event_type or '*'}", None
    return True, "执行事件已写入", row