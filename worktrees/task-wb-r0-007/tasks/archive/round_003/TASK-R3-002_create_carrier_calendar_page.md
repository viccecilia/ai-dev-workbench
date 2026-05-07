### TASK-R3-002 建立车公司端任务日历页面基础布局

**Priority:** P0  
**Related Files:** portal_carrier/calendar_page.py, portal_carrier/main.py, ui/inject.py  
**Related Tables:**  
**Tests to Run:** python -m py_compile portal_carrier/calendar_page.py  
**Done Definition:** 车公司端任务日历页面具备基础布局：标题、日期切换、时间轴容器、空态提示。

#### 目标
从 0 到 1 建立车公司端任务日历页面，而不是继续停留在“没有页面”。

#### 页面最低要求
- 页面标题
- 日期选择 / 周期切换
- 日历主容器
- 空态提示
- 与车公司端现有主题风格一致

#### 明确限制
- 本任务不要求接入司机
- 本任务不要求排班拖拽
- 本任务不要求复杂交互弹窗
- 只做一个可承载真实数据的基础页面

#### 成功标志
- 页面能打开
- 页面结构完整
- 没有真实订单时也能正常显示空态
