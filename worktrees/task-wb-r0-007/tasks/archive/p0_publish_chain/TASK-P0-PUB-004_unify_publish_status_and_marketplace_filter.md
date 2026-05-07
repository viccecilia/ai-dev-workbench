### TASK-P0-PUB-004 统一发布状态与 marketplace 过滤
状态: todo
模块: publish_chain
优先级: P0
FlowCode: FLOW-001

目标
统一发布动作后的状态字段，保证 marketplace 的过滤条件与发布态一致。

说明
当前测试订单虽然进入了 orders，但状态仍可能是 待发布 / not_pooled / is_publishable=0，导致车公司大厅查不到。需要统一发布态，并核对 list_marketplace_orders 的过滤逻辑。

涉及文件
- portal_agency/publish_page.py
- repo/order_pool_repo.py
- repo/dispatch_assignment_repo.py
- repo/dispatch_assignment_repo_fix.py

涉及表
- orders
- order_pool
- dispatch_assignments

测试
- python -m py_compile "repo/dispatch_assignment_repo.py"

完成定义
- status_main / pool_status / publish_status / is_publishable 对齐
- marketplace_visible = ok
- 车公司大厅可以看到发布单
