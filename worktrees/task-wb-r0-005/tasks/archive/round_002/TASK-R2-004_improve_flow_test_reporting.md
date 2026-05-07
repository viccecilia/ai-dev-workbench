### TASK-R2-004 增强发布链路测试结果分层输出

**Priority:** P1  
**Related Files:** scripts/run_flow_test.py, scripts/flow_test_service.py  
**Related Tables:** orders, order_pool  
**Tests to Run:** python scripts/run_flow_test.py --flow-code FLOW-001  
**Done Definition:** flow test 报告能清晰区分 create_order / orders_exists / order_pool_exists / marketplace_visible 各层结果。

#### 目标
让发布链路测试结果更适合交给 Plus 复核，而不是只给一个模糊失败。

#### 修改要求
- 清晰输出每一层：
  - create_order
  - orders_exists
  - order_pool_exists
  - marketplace_visible
- 如失败，尽量指出失败层级
- 报告结果适合写入 handoff log

#### 成功标志
flow test 输出具备明确分层，不再只有笼统成功或失败。
