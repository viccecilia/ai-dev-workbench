# PROJECT_OVERVIEW

当前项目是一个四端统一底层的数据驱动系统，主链路围绕 orders 主表展开。

## 当前重点
- 统一 orders 主键与业务编号口径
- 收口 dispatch_assignments 为正式派车事实表
- 保证司机任务读取链路只走 binding + assignment
