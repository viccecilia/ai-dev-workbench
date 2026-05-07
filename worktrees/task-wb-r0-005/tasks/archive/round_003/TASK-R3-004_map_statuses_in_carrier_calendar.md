### TASK-R3-004 在车公司端任务日历中映射订单状态

**Priority:** P1  
**Related Files:** portal_carrier/calendar_page.py, repo/order_pool_repo.py  
**Related Tables:** order_pool, orders  
**Tests to Run:** python -m py_compile portal_carrier/calendar_page.py  
**Done Definition:** 车公司端任务日历能按状态区分订单显示，至少区分未执行、进行中、已完成、已取消。

#### 目标
让车公司端日历不仅有订单条，还能表达状态。

#### 修改要求
- 统一状态文字映射
- 与旅行社端现有状态体系尽量保持一致
- 使用颜色 / 标签 / 文本区分状态
- 对无法识别的状态提供兜底显示

#### 成功标志
- 不同状态在日历里可区分
- 不会因为未知状态直接报错
- 状态映射逻辑集中管理，不要散落多处
