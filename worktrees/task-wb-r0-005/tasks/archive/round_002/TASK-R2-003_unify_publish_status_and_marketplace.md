### TASK-R2-003 统一发布状态字段与 marketplace 可见条件

**Priority:** P0  
**Related Files:** repo/order_pool_repo.py, portal_carrier/main.py, repo/orders_repo.py  
**Related Tables:** orders, order_pool  
**Tests to Run:** python scripts/run_flow_test.py --flow-code FLOW-001  
**Done Definition:** marketplace_visible=ok，车公司端查询逻辑能看到已发布订单。

#### 目标
让发布后的订单在业务状态上真正属于“已发布可接单”，并且能通过 marketplace 的过滤条件。

#### 重点检查
1. `status_main`
2. `pool_status`
3. `publish_status`
4. `is_publishable`
5. `published_at`
6. `list_marketplace_orders` 或类似函数的过滤条件

#### 修改要求
- 统一发布后状态值
- 修正 marketplace 查询条件与状态字段不一致的问题
- 保证 order_pool 中状态值能被车公司端识别

#### 成功标志
flow test 中出现：

```text
marketplace_visible = ok
```

并且 orders / order_pool 中状态字段不再停留在“待发布 / not_pooled / is_publishable=0”之类无效状态。
