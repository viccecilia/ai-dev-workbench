### TASK-R3-003 将真实订单接入车公司端任务日历

**Priority:** P0  
**Related Files:** portal_carrier/calendar_page.py, repo/order_pool_repo.py, repo/orders_repo.py  
**Related Tables:** order_pool, orders  
**Tests to Run:** python -m py_compile portal_carrier/calendar_page.py  
**Done Definition:** 车公司端任务日历可以加载真实订单，并显示至少送迎和包车两类订单。

#### 目标
把车公司端当前已经能看到的真实订单，接入到任务日历页面中展示。

#### 数据来源建议
优先从以下来源读取：
1. 车公司端当前 marketplace 可见订单来源
2. order_pool
3. 必要时补充 orders

#### 修改要求
- 不要造假数据
- 优先复用车公司端当前已可见订单查询逻辑
- 将订单映射为日历条或时间块
- 至少支持送迎 / 包车两种类型展示

#### 成功标志
- 新发布的真实订单会出现在车公司端日历
- 送迎和包车都能展示
- 时间、摘要、状态基本可辨认
