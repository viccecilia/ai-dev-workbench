### TASK-P0-PUB-005 修复 Workbench Flow Test 清理与兼容性
状态: todo
模块: workbench_flow_test
优先级: P0
FlowCode: FLOW-001

目标
修复 flow test 自身的 cleanup 与兼容性问题，避免测试器制造假失败。

说明
当前日志中出现 no such column: order_id，且测试单 order_code 会重复。需要让 cleanup 先读取表结构，再决定删除条件，同时保证每轮测试单号唯一。

涉及文件
- flow_tests/publish_to_pool.py
- scripts/run_flow_test.py
- scripts/flow_test_service.py
- scripts/flow_assertions.py

涉及表
- orders
- order_pool
- dispatch_assignments

测试
- python -m py_compile "flow_tests/publish_to_pool.py"

完成定义
- cleanup 不再因字段名假设报错
- 测试单号自动唯一
- flow report 分层输出 create_order / orders_exists / order_pool_exists / marketplace_visible
