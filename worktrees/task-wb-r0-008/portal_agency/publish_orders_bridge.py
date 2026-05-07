from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple


logger = logging.getLogger(__name__)


@dataclass
class PublishResult:
    """发布订单的结果封装。

    - success_count: 成功发布数量
    - total: 输入的总订单数量
    - ids: 成功发布后返回的订单标识列表（由发布器决定格式）
    - errors: 失败或校验错误信息
    """

    success_count: int
    total: int
    ids: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return self.success_count == self.total and not self.errors


class PublishOrdersBridge:
    """Portal-Agency 发布订单的桥接器。

    设计目标：
    - 提供稳定的入口：validate -> transform -> publish
    - 允许外部注入发布实现（publisher），以便与不同数据层耦合
    - 默认实现不依赖项目内其它模块，保证模块可用性
    """

    def __init__(
        self,
        publisher: Optional[Callable[[Sequence[Mapping[str, Any]]], Tuple[int, List[str]]]] = None,
    ) -> None:
        # publisher 接口约定：输入为订单字典序列，返回 (成功数量, 成功的ID列表)
        self._publisher = publisher

    def set_publisher(self, publisher: Callable[[Sequence[Mapping[str, Any]]], Tuple[int, List[str]]]) -> None:
        self._publisher = publisher
        logger.debug("PublishOrdersBridge publisher set: %r", publisher)

    # ---- Pipeline ----
    def validate_orders(self, orders: Optional[Iterable[Mapping[str, Any]]]) -> List[str]:
        """最小化校验：
        - 允许空列表（当作无操作）
        - 必须为可迭代的 Mapping 项
        - 不强加具体字段约束（由上层或实际 publisher 决定）
        返回：错误消息列表（空列表代表通过）
        """
        errors: List[str] = []

        if orders is None:
            return []

        # 尝试一次性转为 list 以便多次遍历
        try:
            seq = list(orders)
        except TypeError:
            return ["orders 应为可迭代对象"]
        except Exception as exc:  # 极端情况下的保护
            logger.exception("转换 orders 为 list 失败: %s", exc)
            return [f"orders 无法遍历: {exc}"]

        for idx, item in enumerate(seq):
            if not isinstance(item, Mapping):
                errors.append(f"第 {idx} 个元素不是字典/Mapping 类型")

        return errors

    def transform(self, orders: Sequence[Mapping[str, Any]]) -> Sequence[Mapping[str, Any]]:
        """转换为发布层可接受的结构。
        目前为直通实现，保留扩展点。
        """
        return orders

    def publish(self, orders: Optional[Iterable[Mapping[str, Any]]]) -> PublishResult:
        # 统一转换为列表，避免多次遍历副作用
        orders_list: List[Mapping[str, Any]] = [] if orders is None else list(orders)

        validate_errors = self.validate_orders(orders_list)
        if validate_errors:
            return PublishResult(success_count=0, total=len(orders_list), ids=[], errors=validate_errors)

        transformed = self.transform(orders_list)

        if not transformed:
            # 空输入视为成功的空操作
            return PublishResult(success_count=0, total=0, ids=[], errors=[])

        try:
            if self._publisher is None:
                # 默认安全回退：不做实际持久化，只返回占位 ID
                ids = [f"local-{i}" for i in range(len(transformed))]
                logger.info(
                    "使用默认发布器（no-op），生成占位 ID 数量=%d", len(ids)
                )
                return PublishResult(success_count=len(ids), total=len(transformed), ids=ids, errors=[])

            success_count, ids = self._publisher(transformed)
            success_count = int(success_count) if success_count is not None else 0
            ids = list(ids or [])

            errors: List[str] = []
            # 如果返回的成功数与 IDs 数量不一致，给出轻量提示但不强制失败
            if success_count != len(ids):
                msg = f"publisher 返回的成功数({success_count})与ID数量({len(ids)})不一致"
                logger.warning(msg)
                errors.append(msg)

            # 如果成功数小于总数，记录提示
            if success_count < len(transformed):
                msg2 = f"发布未全部成功: {success_count}/{len(transformed)}"
                logger.warning(msg2)
                errors.append(msg2)

            return PublishResult(success_count=success_count, total=len(transformed), ids=ids, errors=errors)
        except Exception as exc:
            logger.exception("发布订单失败: %s", exc)
            return PublishResult(success_count=0, total=len(transformed), ids=[], errors=[str(exc)])


# ---- 模块级便捷方法与单例 ----
_bridge_singleton: Optional[PublishOrdersBridge] = None


def get_bridge() -> PublishOrdersBridge:
    global _bridge_singleton
    if _bridge_singleton is None:
        _bridge_singleton = PublishOrdersBridge()
    return _bridge_singleton


def set_publisher(publisher: Callable[[Sequence[Mapping[str, Any]]], Tuple[int, List[str]]]) -> None:
    get_bridge().set_publisher(publisher)


def validate_orders(orders: Optional[Iterable[Mapping[str, Any]]]) -> List[str]:
    return get_bridge().validate_orders(orders)


def publish_orders(orders: Optional[Iterable[Mapping[str, Any]]]) -> PublishResult:
    return get_bridge().publish(orders)


__all__ = [
    "PublishOrdersBridge",
    "PublishResult",
    "get_bridge",
    "set_publisher",
    "validate_orders",
    "publish_orders",
]
