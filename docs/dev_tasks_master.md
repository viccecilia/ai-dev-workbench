# DaDa 开发任务清单 v1

> 来源：
> - AI 开发工作台目录结构蓝图 v1
> - DADA 四端底层逻辑总蓝图 v1
> - DADA 订单生命周期泳道图 v1
> - DADA 四端页面-表-动作对照表 v1
>
> 导入建议：
> - 将本文件保存到 `AI_dev_workbench/docs/dev_tasks_master.md`
> - 在 Workbench 的 Task Center 中填写该本地 Windows 路径后导入

---

## 导入格式说明

每个任务使用如下结构：

### TASK-XXXX 标题
状态: todo
模块: xxx
优先级: P0

目标:
一句话说明任务目标

涉及表:
table_a
table_b

涉及页面:
页面A
页面B

相关文件:
repo/a.py
ui/b.py

测试:
- 要跑的测试1
- 要跑的测试2

完成定义:
- 条件1
- 条件2

---

## P0 基础主链路

### TASK-P0-001 统一 orders 主表主键与编号口径
状态: todo
模块: core_orders
优先级: P0

目标:
统一订单唯一标识使用规则，明确 `orders.id` 为主事实主键，`order_code` 为展示编号，停止混用 oid / order_id / order_code。

涉及表:
orders
order_pool
dispatch_assignments
order_execution_events

涉及页面:
旅行社发布页
订单大厅
调度中心
司机任务页
平台监控页

相关文件:
repo/orders_repo.py
repo/order_pool_repo.py
repo/dispatch_repo.py
repo/events_repo.py

测试:
- SQL 检查 orders 与过程表关联字段是否统一
- 全链路创建/发布/接单/派车后 ID 关联一致
- 搜索代码中旧字段引用并清理

完成定义:
- 全项目主事实统一使用 orders.id
- 过程表外键口径统一
- 页面和 repo 层不再混用 oid / order_id / order_code

### TASK-P0-002 统一 orders.current_status 状态字典
状态: todo
模块: status_core
优先级: P0

目标:
统一订单当前状态字典，所有端口围绕 `orders.current_status` 读取当前状态。

涉及表:
orders

涉及页面:
旅行社订单台账
旅行社详情页
车公司我的订单
车公司执行监控页
司机当前任务页
平台监控页

相关文件:
core/status.py
repo/orders_repo.py
ui/status_dictionary.py

测试:
- 状态字典单元检查
- 台账/详情/监控读取 current_status 一致
- 旧状态字段兼容映射检查

完成定义:
- current_status 成为唯一当前状态入口
- 旧零散状态字段仅做兼容，不再直接驱动页面
- 状态字典文档化并落入 docs

### TASK-P0-003 统一 order_execution_events 事件类型字典
状态: todo
模块: events_core
优先级: P0

目标:
统一事件表 event_type 命名与写入入口，覆盖 publish / accept / assign / driver_departed / arrived / picked_up / in_service / completed / abnormal / settlement_started / settled。

涉及表:
order_execution_events
orders

涉及页面:
旅行社详情时间线
车公司执行监控页
司机进度页
平台时间线

相关文件:
repo/events_repo.py
services/order_event_service.py
portal_driver/status_page.py

测试:
- 各动作写事件后的 event_type 一致性检查
- 时间线顺序正确
- 非法 event_type 被拒绝

完成定义:
- 事件类型字典固定
- 所有事件写入统一走服务层
- 时间线页统一读取同一套事件

### TASK-P0-004 发布订单动作统一落表
状态: todo
模块: publish_flow
优先级: P0

目标:
旅行社点击发布时，必须同时写入 `orders`、`order_pool`、`order_execution_events`，确保订单真正进入市场。

涉及表:
orders
order_pool
order_execution_events

涉及页面:
旅行社发布页
旅行社订单台账
车公司订单大厅
平台监控页

相关文件:
portal_agency/publish_page.py
repo/orders_repo.py
repo/order_pool_repo.py
repo/events_repo.py

测试:
- 发布动作后 orders.booking_status=published
- order_pool 生成对应记录
- event_type=publish 写入成功
- 订单大厅可见

完成定义:
- 发布后主表、池表、事件表全部同步
- 旅行社、车公司、平台三端可见性正确

### TASK-P0-005 接单动作必须同步 orders 主表
状态: todo
模块: accept_flow
优先级: P0

目标:
车公司接单时，禁止只改池表，必须同步更新 `orders.carrier_company_id / booking_status / current_status` 并写 accept 事件。

涉及表:
order_pool
orders
order_execution_events

涉及页面:
车公司订单大厅
车公司我的订单
旅行社订单台账
平台监控页

相关文件:
portal_carrier/order_hall.py
repo/order_pool_repo.py
repo/orders_repo.py
repo/events_repo.py

测试:
- 接单后主表归属正确
- 我的订单页可见
- 旅行社端状态更新
- 平台监控同步可见

完成定义:
- 接单动作主表/池表/事件表完整同步
- 不存在只改池表的路径

### TASK-P0-006 启用 dispatch_assignments 作为唯一正式派车事实表
状态: todo
模块: dispatch_core
优先级: P0

目标:
所有正式派车动作必须写入 `dispatch_assignments`，没有 assignment 记录就不算完成派车。

涉及表:
dispatch_assignments
orders
order_execution_events

涉及页面:
车公司调度中心
车公司日历
司机当前任务
旅行社详情页
平台监控页

相关文件:
repo/dispatch_repo.py
services/dispatch_service.py
portal_carrier/dispatch_page.py

测试:
- 派车后 assignment 记录存在
- orders.assigned_driver_id / assigned_vehicle_id 同步
- event_type=assign 写入成功
- 司机端能取到单

完成定义:
- dispatch_assignments 成为唯一派车事实来源
- 所有派车页面和查询统一依赖 assignment

### TASK-P0-007 司机取单逻辑改为 binding + assignment 驱动
状态: todo
模块: driver_binding
优先级: P0

目标:
司机端取单严格走 `username -> driver_user_bindings -> driver_id -> dispatch_assignments -> orders`，禁止直接靠 driver_name 模糊匹配。

涉及表:
driver_user_bindings
dispatch_assignments
orders

涉及页面:
司机当前任务页
司机即将任务页
司机日历页

相关文件:
portal_driver/main.py
repo/driver_binding_repo.py
repo/dispatch_repo.py

测试:
- 司机登录后可取到自己的任务
- 不同司机账号不会串单
- 无 binding 时提示正确

完成定义:
- 司机端所有任务查询统一依赖 binding + assignment
- 移除按用户名或 driver_name 模糊查单逻辑

### TASK-P0-008 司机状态上报统一写事件并同步主表
状态: todo
模块: driver_execution
优先级: P0

目标:
司机点击出发/到达/接客/服务中/完成/异常时，统一写 `order_execution_events`，并同步 `orders.execution_status` 与 `orders.current_status`。

涉及表:
order_execution_events
orders
dispatch_assignments

涉及页面:
司机状态上报页
司机进度页
车公司执行监控页
旅行社详情页

相关文件:
portal_driver/status_page.py
services/order_event_service.py
repo/orders_repo.py

测试:
- 每个按钮均产生对应事件
- 主表状态同步更新
- 车公司/旅行社/平台看到一致状态

完成定义:
- 状态上报全量走统一服务层
- 事件与主表状态永远同步

### TASK-P0-009 完成后自动进入待结算
状态: todo
模块: settlement_trigger
优先级: P0

目标:
司机完成订单后，自动将 `orders.settlement_status` 设为 pending，启动财务主链路。

涉及表:
orders
order_execution_events

涉及页面:
司机状态上报页
车公司结算页
旅行社订单详情页
平台财务监控页

相关文件:
services/order_complete_service.py
repo/orders_repo.py

测试:
- 完成事件写入后 settlement_status 自动变 pending
- 车公司待结算列表可见
- 重复点击完成不会重复污染状态

完成定义:
- 完成 -> 待结算 自动触发稳定
- 财务链路可以继续推进

### TASK-P0-010 三端日历统一数据源
状态: todo
模块: calendar_unified
优先级: P0

目标:
统一三端日历数据来源为 `orders + dispatch_assignments + order_execution_events`，仅展示视角不同。

涉及表:
orders
dispatch_assignments
order_execution_events
drivers
vehicles

涉及页面:
旅行社日历
车公司日历
司机日历

相关文件:
dispatch_calendar/page.py
dispatch_calendar/timeline.py
portal_carrier/calendar_page.py
portal_driver/calendar_page.py

测试:
- 三端同一订单时间位置一致
- 派车后司机/车辆视角日历可见
- 状态变化在日历块中同步

完成定义:
- 三端日历共用底层事实层
- 仅视角和字段展示不同

### TASK-P0-011 平台监控统一读取 orders.current_status
状态: todo
模块: platform_monitor
优先级: P0

目标:
平台端不拼接多个状态来源，统一读取 orders.current_status 作为全局当前状态。

涉及表:
orders
order_execution_events

涉及页面:
平台监控页
平台异常治理页
平台财务监控页

相关文件:
portal_platform/monitor_page.py
repo/orders_repo.py

测试:
- 平台监控状态与旅行社/车公司一致
- 异常订单高亮正确
- 完成/待结算/已结算状态可区分

完成定义:
- 平台监控状态统一口径
- 不再依赖多个页面自算状态

### TASK-P0-012 建立订单主链路端到端回归测试
状态: todo
模块: e2e_core
优先级: P0

目标:
为创建 -> 发布 -> 接单 -> 派车 -> 司机执行 -> 完成 -> 待结算 建立最小闭环回归。

涉及表:
orders
order_pool
dispatch_assignments
order_execution_events

涉及页面:
旅行社发布页
车公司大厅
调度中心
司机状态页
结算页

相关文件:
tests/e2e/test_order_lifecycle.py
tests/sql_checks/order_lifecycle_checks.sql

测试:
- E2E 全流程回归
- SQL 状态检查
- 关键事件顺序检查

完成定义:
- 至少一套自动回归脚本可跑通
- 关键主链路动作可重复验证

---

## P1 核心业务页面与流程

### TASK-P1-001 重构旅行社订单录入/发布页
状态: todo
模块: agency_publish
优先级: P1

目标:
统一旅行社端订单录入、编辑、批量识别与发布逻辑，确保字段归口清晰。

涉及表:
orders
order_pool
order_execution_events

涉及页面:
旅行社发布页
旅行社订单台账

相关文件:
portal_agency/publish_page.py

测试:
- 新建订单
- 编辑订单
- 批量识别后回写字段
- 发布后进入订单池

完成定义:
- 录入/编辑/发布流程闭环
- 字段归口清晰，不重复写入

### TASK-P1-002 旅行社订单台账统一状态与结算展示
状态: todo
模块: agency_ledger
优先级: P1

目标:
台账页统一读取 current_status / settlement_status，展示全生命周期进度。

涉及表:
orders
order_pool
dispatch_assignments
order_execution_events

涉及页面:
旅行社订单台账

相关文件:
portal_agency/orders_page.py

测试:
- 已发布/已接单/已派车/执行中/已完成/待结算状态展示正确
- 条件筛选正确

完成定义:
- 台账页状态不再依赖零散字段
- 状态与详情页一致

### TASK-P1-003 旅行社订单详情页接单/派车/时间线摘要
状态: todo
模块: agency_detail
优先级: P1

目标:
旅行社详情页完整展示接单信息、派车摘要、执行时间线与财务摘要。

涉及表:
orders
order_pool
dispatch_assignments
order_execution_events
carrier_settlements

涉及页面:
旅行社订单详情页

相关文件:
portal_agency/order_detail.py

测试:
- 可看到接单车公司
- 可看到派车司机与车辆
- 时间线顺序正确

完成定义:
- 详情页成为旅行社侧单张订单真相页

### TASK-P1-004 旅行社日历页与 assignment / event 进一步统一
状态: todo
模块: agency_calendar
优先级: P1

目标:
在现有较成熟旅行社日历基础上，强化 assignment 与 event 摘要展示。

涉及表:
orders
dispatch_assignments
order_execution_events

涉及页面:
旅行社日历页

相关文件:
dispatch_calendar/page.py
dispatch_calendar/timeline.py

测试:
- 块详情展示派车摘要与执行进度
- 快速录单仍可用

完成定义:
- 日历块信息与详情页口径一致

### TASK-P1-005 重构车公司订单大厅接单逻辑
状态: todo
模块: carrier_hall
优先级: P1

目标:
车公司订单大厅浏览/接单/一口价接单的所有动作统一经服务层，避免主表漏同步。

涉及表:
order_pool
orders
order_execution_events

涉及页面:
车公司订单大厅

相关文件:
portal_carrier/order_hall.py
services/accept_service.py

测试:
- 普通接单
- 一口价接单
- 已接单订单不重复接单

完成定义:
- 大厅接单逻辑稳定
- 主表/池表/事件表一致

### TASK-P1-006 车公司我的订单页按当前状态统一读取
状态: todo
模块: carrier_orders
优先级: P1

目标:
车公司我的订单页统一按 current_status 展示待派车、执行中、已完成、待结算等列表。

涉及表:
orders
dispatch_assignments
order_execution_events

涉及页面:
车公司我的订单页

相关文件:
portal_carrier/my_orders.py

测试:
- 各分组订单准确
- 与订单大厅/调度中心跳转一致

完成定义:
- 我的订单页成为车公司主工作列表

### TASK-P1-007 调度中心正式派车流程闭环
状态: todo
模块: carrier_dispatch
优先级: P1

目标:
调度中心中选择司机/车辆后，完整写入 assignment、同步主表、写 assign 事件。

涉及表:
dispatch_assignments
orders
order_execution_events
drivers
vehicles

涉及页面:
车公司调度中心

相关文件:
portal_carrier/dispatch_page.py
services/dispatch_service.py

测试:
- 派车成功
- 改派成功
- 重复派车校验
- 司机端立即出现任务

完成定义:
- 调度中心成为正式派车唯一入口

### TASK-P1-008 车公司执行监控页
状态: todo
模块: carrier_execution
优先级: P1

目标:
展示执行中订单的事件节点、异常、司机反馈，并支持车公司补录处理。

涉及表:
orders
dispatch_assignments
order_execution_events

涉及页面:
车公司执行监控页

相关文件:
portal_carrier/execution_monitor.py

测试:
- 节点时间线正确
- 补录备注成功
- 异常订单高亮

完成定义:
- 车公司能实时盯执行状态

### TASK-P1-009 车公司日历页（司机/车辆/订单三视角）
状态: todo
模块: carrier_calendar
优先级: P1

目标:
新增车公司日历页，支持司机/车辆/订单三种视角查看资源占用与订单排程。

涉及表:
orders
dispatch_assignments
order_execution_events
drivers
vehicles

涉及页面:
车公司日历页

相关文件:
portal_carrier/calendar_page.py

测试:
- 司机视角排程正确
- 车辆视角占用正确
- 点击块可查看或改派

完成定义:
- 车公司端具备资源调度日历

### TASK-P1-010 司机当前任务页
状态: todo
模块: driver_current
优先级: P1

目标:
司机登录后优先显示当前任务与最近即将任务，基于 assignment 驱动。

涉及表:
driver_user_bindings
dispatch_assignments
orders
order_execution_events

涉及页面:
司机当前任务页

相关文件:
portal_driver/current_task.py

测试:
- 当前订单识别正确
- 无当前任务时展示即将任务
- 不串单

完成定义:
- 当前任务页成为司机首页

### TASK-P1-011 司机即将任务页
状态: todo
模块: driver_upcoming
优先级: P1

目标:
展示司机后续待执行任务列表，按时间排序。

涉及表:
dispatch_assignments
orders

涉及页面:
司机即将任务页

相关文件:
portal_driver/upcoming_tasks.py

测试:
- 未来任务排序正确
- 时间区间筛选正确

完成定义:
- 司机后续排程清晰可见

### TASK-P1-012 司机任务详情页
状态: todo
模块: driver_detail
优先级: P1

目标:
司机查看单张任务的详细要求、路线摘要、备注、时间线入口。

涉及表:
orders
dispatch_assignments
order_execution_events

涉及页面:
司机任务详情页

相关文件:
portal_driver/task_detail.py

测试:
- 详情信息完整
- 跳转上报页正常

完成定义:
- 司机任务执行前信息完整

### TASK-P1-013 司机进度页 / 时间线页
状态: todo
模块: driver_timeline
优先级: P1

目标:
司机端展示当前订单执行进度节点，统一读取事件表。

涉及表:
order_execution_events
orders

涉及页面:
司机进度页

相关文件:
portal_driver/timeline_page.py

测试:
- 节点按时间顺序展示
- 异常节点可高亮

完成定义:
- 司机端时间线口径和车公司/旅行社一致

### TASK-P1-014 司机状态上报页
状态: todo
模块: driver_status
优先级: P1

目标:
司机点击按钮上报出发/到达/接客/服务中/完成/异常。

涉及表:
orders
dispatch_assignments
order_execution_events

涉及页面:
司机状态上报页

相关文件:
portal_driver/status_page.py

测试:
- 六类按钮全部可写事件
- 重复点击幂等处理
- 状态同步正确

完成定义:
- 状态上报页成为唯一执行动作入口

### TASK-P1-015 司机附件上传页
状态: todo
模块: driver_upload
优先级: P1

目标:
司机上传接客、服务、异常相关图片或文件，并与事件关联。

涉及表:
order_execution_events

涉及页面:
司机附件上传页

相关文件:
portal_driver/upload_page.py

测试:
- 上传成功
- 附件与事件关联成功

完成定义:
- 执行过程可以附带图片证据

### TASK-P1-016 平台全局订单监控页
状态: todo
模块: platform_orders
优先级: P1

目标:
平台端集中查看所有订单当前状态、异常、执行进度与财务阶段。

涉及表:
orders
order_execution_events
dispatch_assignments

涉及页面:
平台监控页

相关文件:
portal_platform/orders_monitor.py

测试:
- 筛选状态/异常/财务阶段
- 查看单张订单时间线

完成定义:
- 平台端具备全局订单监控能力

---

## P2 车公司资源系统与治理

### TASK-P2-001 司机管理页
状态: todo
模块: carrier_driver_admin
优先级: P2

目标:
新增/编辑司机信息，管理语言、证照、所属车公司、启用状态。

涉及表:
drivers

涉及页面:
车公司司机管理页

相关文件:
portal_carrier/drivers_page.py

测试:
- 新增司机
- 编辑司机
- 启停司机

完成定义:
- drivers 表可完整维护

### TASK-P2-002 司机账号绑定页
状态: todo
模块: carrier_driver_binding
优先级: P2

目标:
维护司机实体与登录账号绑定关系。

涉及表:
driver_user_bindings
drivers

涉及页面:
车公司司机绑定页

相关文件:
portal_carrier/driver_bindings_page.py

测试:
- 新增绑定
- 修改绑定
- 绑定后司机端能取单

完成定义:
- binding 维护页面可用

### TASK-P2-003 车辆管理页
状态: todo
模块: carrier_vehicle_admin
优先级: P2

目标:
维护车辆档案、车型、颜色、座位数、车牌、雪胎等配置。

涉及表:
vehicles

涉及页面:
车公司车辆管理页

相关文件:
portal_carrier/vehicles_page.py

测试:
- 新增车辆
- 编辑车辆
- 标记可用/不可用

完成定义:
- vehicles 表可完整维护

### TASK-P2-004 车辆维护保养记录表与页面
状态: todo
模块: carrier_maintenance
优先级: P2

目标:
落地 vehicle_maintenance_records，并提供保养、维修、检查、到期提醒管理页。

涉及表:
vehicle_maintenance_records
vehicles

涉及页面:
车公司维护保养页

相关文件:
repo/maintenance_repo.py
portal_carrier/maintenance_page.py

测试:
- 新增维护记录
- 按车辆查看历史
- 到期提醒可筛选

完成定义:
- 维护流程可追踪

### TASK-P2-005 车辆事故记录表与页面
状态: todo
模块: carrier_accident
优先级: P2

目标:
落地 vehicle_accident_records，并支持事故描述、保险公司、理赔状态与附件。

涉及表:
vehicle_accident_records
vehicles
drivers
orders

涉及页面:
车公司事故处理页

相关文件:
repo/accident_repo.py
portal_carrier/accident_page.py

测试:
- 新增事故记录
- 关联车辆/司机/订单
- 理赔状态更新

完成定义:
- 事故处理形成专门链路

### TASK-P2-006 司机排班 / 出勤记录
状态: todo
模块: carrier_attendance
优先级: P2

目标:
新增 driver_attendance_records，管理司机排班、出勤和休息。

涉及表:
driver_attendance_records
drivers

涉及页面:
车公司司机排班页

相关文件:
repo/attendance_repo.py
portal_carrier/attendance_page.py

测试:
- 记录出勤
- 排班查询
- 与调度候选联动

完成定义:
- 司机排班具备基础能力

### TASK-P2-007 资源占用看板
状态: todo
模块: carrier_resource_board
优先级: P2

目标:
集中查看司机/车辆占用、空闲、维护中状态。

涉及表:
drivers
vehicles
dispatch_assignments
vehicle_maintenance_records

涉及页面:
车公司资源看板页

相关文件:
portal_carrier/resource_board.py

测试:
- 空闲/占用/维护状态展示正确
- 与日历数据一致

完成定义:
- 资源调度有统一总览

### TASK-P2-008 平台异常治理页
状态: todo
模块: platform_abnormal
优先级: P2

目标:
平台端集中查看异常订单，支持治理备注、跟进状态、风险分级。

涉及表:
orders
order_execution_events
vehicle_accident_records

涉及页面:
平台异常治理页

相关文件:
portal_platform/abnormal_page.py

测试:
- 异常订单筛选
- 异常处理备注
- 事故类异常联动

完成定义:
- 平台端具备异常治理能力

### TASK-P2-009 平台地点库审批流程
状态: todo
模块: platform_location_library
优先级: P2

目标:
平台端维护统一地点库，对未知地点进行审核和收录。

涉及表:
location_library
location_pending_queue

涉及页面:
平台地点库页

相关文件:
repo/location_repo.py
portal_platform/location_library_page.py

测试:
- 新地点进入待审池
- 审核后进入正式库

完成定义:
- 地点识别归入统一地点库闭环

### TASK-P2-010 平台资源库规范化
状态: todo
模块: platform_resource_library
优先级: P2

目标:
统一平台侧车辆/司机/资源词典与规范化口径。

涉及表:
drivers
vehicles
resource_dictionary

涉及页面:
平台资源规范页

相关文件:
portal_platform/resource_dictionary_page.py

测试:
- 资源词典查询
- 规范项维护

完成定义:
- 平台拥有资源规范治理能力

### TASK-P2-011 系统状态字典文档化与配置化
状态: todo
模块: config_status_dict
优先级: P2

目标:
将 booking_status / execution_status / settlement_status / assignment_status 等集中配置与文档化。

涉及表:
无

涉及页面:
配置页（可后续）

相关文件:
config/status_dictionary.json
docs/STATE_DICTIONARY.md

测试:
- 配置加载成功
- 代码引用统一

完成定义:
- 状态字典集中管理

### TASK-P2-012 页面-表-动作影响映射落地
状态: todo
模块: impact_map
优先级: P2

目标:
把页面-表-动作对照关系沉淀为开发辅助文档或配置，便于变更影响分析。

涉及表:
无

涉及页面:
全端口

相关文件:
docs/TASK_DEPENDENCY_MAP.md
docs/IMPACT_MAP.md

测试:
- 至少覆盖核心页面
- 变更时可追溯影响

完成定义:
- 页面与底层动作关系可追踪

---

## P3 财务系统与 Workbench 完善

### TASK-P3-001 落地 carrier_settlements 表
状态: todo
模块: finance_carrier
优先级: P3

目标:
承载车公司维度结算记录，包括应收金额、状态、更新时间。

涉及表:
carrier_settlements
orders

涉及页面:
车公司结算页
平台财务监控页

相关文件:
repo/carrier_settlement_repo.py

测试:
- 创建结算记录
- 读取待结算列表
- 更新状态

完成定义:
- 车公司结算表正式落地

### TASK-P3-002 车公司结算页
状态: todo
模块: carrier_finance_page
优先级: P3

目标:
车公司查看待请款、已请款、已结算订单，并推进结算状态。

涉及表:
orders
carrier_settlements

涉及页面:
车公司结算页

相关文件:
portal_carrier/finance_page.py

测试:
- 待结算筛选
- 发起请款
- 状态推进

完成定义:
- 车公司侧结算页可用

### TASK-P3-003 旅行社付款进度展示
状态: todo
模块: agency_finance
优先级: P3

目标:
旅行社查看订单付款进度与结算摘要。

涉及表:
orders
carrier_settlements
agency_payments

涉及页面:
旅行社订单详情页
旅行社财务页

相关文件:
portal_agency/finance_page.py

测试:
- 付款进度展示
- 单张订单结算摘要

完成定义:
- 旅行社可见财务进度

### TASK-P3-004 平台财务监控页
状态: todo
模块: platform_finance
优先级: P3

目标:
平台端查看全局待结算、已结算、异常财务订单。

涉及表:
orders
carrier_settlements
platform_finance_logs

涉及页面:
平台财务监控页

相关文件:
portal_platform/finance_monitor.py

测试:
- 全局统计
- 异常结算订单筛选

完成定义:
- 平台具备财务监督视图

### TASK-P3-005 财务审计日志
状态: todo
模块: finance_audit
优先级: P3

目标:
记录关键财务动作审计日志。

涉及表:
platform_finance_logs
carrier_settlements

涉及页面:
平台财务监控页

相关文件:
repo/platform_finance_log_repo.py

测试:
- 财务动作写日志
- 日志可查询

完成定义:
- 财务动作可追踪审计

### TASK-P3-006 agency_payments 表与流程
状态: todo
模块: finance_agency_payments
优先级: P3

目标:
记录旅行社侧付款记录与付款状态。

涉及表:
agency_payments
orders

涉及页面:
旅行社财务页
平台财务页

相关文件:
repo/agency_payment_repo.py

测试:
- 创建付款记录
- 付款状态更新

完成定义:
- 旅行社付款记录可追踪

### TASK-P3-007 快照与里程碑规则完善
状态: todo
模块: workbench_snapshot_rules
优先级: P3

目标:
完善 Workbench 的自动快照规则、里程碑命名、manifest 信息。

涉及表:
snapshot_records

涉及页面:
Workbench Snapshots

相关文件:
config/snapshot_rules.json
scripts/snapshot_service.py

测试:
- 任务完成自动快照
- 里程碑快照命名正确
- manifest 完整

完成定义:
- 快照系统规则化

### TASK-P3-008 Workbench 自动差距转任务
状态: todo
模块: workbench_gap_to_task
优先级: P3

目标:
让 Workbench 扫描到的 failed / warning 能自动转成下一步任务候选。

涉及表:
repo_scan_runs
spec_checks
dev_tasks

涉及页面:
Workbench Inspector
Workbench Task Center

相关文件:
scripts/local_repo_inspector.py
scripts/task_import_service.py
scripts/task_check_service.py

测试:
- failed 检查可转任务候选
- 任务去重正确

完成定义:
- Workbench 开始具备自驱推进能力
