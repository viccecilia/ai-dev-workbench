# Task Import Format

使用下面格式写 `docs/dev_tasks_master.md`，然后在 Task Center 中点击“导入任务清单”。

```md
### TASK-P0-001 统一 orders 主表结构
状态: todo
模块: core_orders
优先级: P0

目标
统一订单主键与编号逻辑。

涉及表
- orders
- order_pool
- dispatch_assignments

涉及页面
- 订单发布页
- 订单大厅
- 调度中心

测试
- python -m pytest
- 手动验证发布/接单/派车主链路

完成定义
- 所有模块统一使用 orders.id
- 不再混用 oid / order_code
```
