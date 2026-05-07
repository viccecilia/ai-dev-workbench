### TASK-P0-PUB-003 打通 orders 到 order_pool 的同步
状态: todo
模块: publish_chain
优先级: P0
FlowCode: FLOW-001

目标
确保旅行社发布后的订单会同步进入 order_pool，而不只是停留在 orders。

说明
当前检测显示 orders_exists 为 true，但 order_pool_exists 为 false，marketplace_visible 也为 false。说明主断点在发布后没有正确入池，或入池状态不满足大厅展示条件。

涉及文件
- portal_agency/publish_page.py
- repo/order_pool_repo.py
- repo/orders_repo.py

涉及表
- orders
- order_pool

测试
- python -m py_compile "portal_agency/publish_page.py"

完成定义
- order_pool_exists = ok
- order_pool_status = ok
- 发布订单已同步到 order_pool
