### TASK-R2-002 打通 orders 到 order_pool 的同步

**Priority:** P0  
**Related Files:** portal_agency/publish_orders_bridge.py, repo/order_pool_repo.py, repo/orders_repo.py  
**Related Tables:** orders, order_pool  
**Tests to Run:** python scripts/run_flow_test.py --flow-code FLOW-001  
**Done Definition:** 发布后订单不只存在于 orders，还会进入 order_pool，order_pool_exists=ok。

#### 目标
确保旅行社发布后的订单，会明确同步进入 `order_pool`，而不是只停留在 `orders`。

#### 重点检查
1. 发布动作后是否显式执行 `order_pool` 插入或同步
2. 是否存在 sync_order_to_pool / publish_to_pool 之类函数未被调用
3. order_pool 插入时是否缺少必要字段
4. 状态是否因默认值或条件判断导致被跳过

#### 修改要求
- 明确补齐 `orders -> order_pool` 的同步逻辑
- 如有需要，新增统一同步函数
- 保证同步后的订单可被 marketplace 查询层识别

#### 成功标志
flow test 中出现：

```text
order_pool_exists = ok
order_pool_status = ok
```
