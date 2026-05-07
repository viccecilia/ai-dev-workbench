### TASK-R3-001 新增车公司端任务日历页面入口

**Priority:** P0  
**Related Files:** portal_carrier/main.py, app.py  
**Related Tables:**  
**Tests to Run:** python -m py_compile portal_carrier/main.py app.py  
**Done Definition:** 车公司端存在“任务日历”页面入口，点击后可进入独立页面，不再只有静态菜单。

#### 目标
在车公司端侧边栏、导航或页面路由中新增“任务日历”入口，并保证页面可访问。

#### 修改要求
- 新增页面菜单项：任务日历
- 与车公司端现有 portal 结构保持一致
- 页面可正常路由，不出现 NameError / ImportError
- 不要求本任务内完成真实数据渲染

#### 成功标志
- 车公司端能看到“任务日历”
- 点击后能进入独立页面
- 页面基础容器正常显示
