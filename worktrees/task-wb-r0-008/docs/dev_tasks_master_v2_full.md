# DaDa 开发任务清单 v2

## P0 核心主链路

### TASK-P0-001 统一 orders 主表主键与编号口径
状态: todo
模块: core_orders
优先级: P0

目标:
统一 orders 主表主键、业务编号与引用口径，禁止 oid / order_id / order_code 混用。

涉及表:
orders
order_pool
dispatch_assignments
order_execution_events

涉及页面:
旅行社发布页
订单大厅
调度中心
司机端任务页
平台监控页

测试:
SQL 检查所有外键引用字段
回归订单创建/发布/接单/派车链路

完成定义:
所有流程统一以 orders.id 作为主关联键
保留 order_code 作为业务展示编号
repo/service/ui 不再混用 oid / order_id / order_code

### TASK-P0-002 统一 orders.current_status 状态字典
状态: todo
模块: core_status
优先级: P0

目标:
统一订单当前状态字段，所有端口读取同一状态口径。

涉及表:
orders

涉及页面:
旅行社订单台账
旅行社详情页
车公司我的订单
平台监控页
司机进度页

测试:
状态流转回归
状态筛选页回归

完成定义:
current_status 统一使用 draft/published/accepted/assigned/driver_departed/arrived/picked_up/in_service/completed/abnormal
列表页与详情页统一读取 current_status

### TASK-P0-003 统一 order_execution_events 事件类型字典
状态: todo
模块: core_events
优先级: P0

目标:
统一发布、接单、派车、司机执行、异常、完成、财务推进事件类型。

涉及表:
order_execution_events

涉及页面:
旅行社详情页
车公司执行监控页
司机状态上报页
平台监控页

测试:
事件写入测试
事件时间线展示测试

完成定义:
publish/accept/assign/driver_departed/arrived/picked_up/in_service/completed/abnormal/settlement_started/settled 统一
所有页面时间线读取同一事件字典

### TASK-P0-004 发布订单动作统一一落表
状态: todo
模块: publish_flow
优先级: P0

目标:
发布订单时必须同时写入主表、订单池、事件表。

涉及表:
orders
order_pool
order_execution_events

涉及页面:
旅行社发布页
订单发布按钮

测试:
发布订单回归
发布后订单大厅可见测试

完成定义:
发布动作同步写入 orders/order_pool/order_execution_events
booking_status/current_status 正确更新为 published

### TASK-P0-005 接单动作必须同步 orders 主表
状态: todo
模块: accept_flow
优先级: P0

目标:
防止只改 order_pool 不改 orders。

涉及表:
order_pool
orders
order_execution_events

涉及页面:
车公司订单大厅
车公司我的订单
旅行社订单台账

测试:
接单动作回归
接单后各端状态一致性检查

完成定义:
接单时必须同步 carrier_company_id/booking_status/current_status
写入 accept 事件
旅行社端与平台端状态同步正确

### TASK-P0-006 启用 dispatch_assignments 作为唯一正式派车事实表
状态: todo
模块: dispatch_core
优先级: P0

目标:
所有正式派车动作都必须写入 dispatch_assignments。

涉及表:
dispatch_assignments
orders
order_execution_events

涉及页面:
调度中心
车公司日历
司机当前任务页
旅行社详情页

测试:
派车动作回归
司机取单回归
日历显示回归

完成定义:
正式派车必须落 dispatch_assignments
orders 同步 assigned_driver_id / assigned_vehicle_id / current_status
assign 事件写入成功

### TASK-P0-007 司机取单逻辑改为 binding + assignment 驱动
状态: todo
模块: driver_binding
优先级: P0

目标:
禁止司机端依赖 driver_name 或用户名模糊匹配订单。

涉及表:
driver_user_bindings
dispatch_assignments
orders

涉及页面:
司机当前任务页
司机即将任务页
司机日历页

测试:
司机登录取单测试
多司机并发任务测试

完成定义:
username -> driver_user_bindings -> driver_id -> dispatch_assignments -> orders
司机端不再直接从 orders 模糊取单

### TASK-P0-008 司机状态上报一写事件并同步主表
状态: todo
模块: driver_report
优先级: P0

目标:
司机出发/到达/接客/服务中/完成/异常必须统一写事件并同步主表。

涉及表:
order_execution_events
orders

涉及页面:
司机状态上报页
司机进度页
车公司执行监控页

测试:
司机状态按钮回归
状态同步 SQL 检查

完成定义:
所有按钮统一写 order_execution_events
orders.execution_status/current_status 同步正确

### TASK-P0-009 完成后自动进入待结算
状态: todo
模块: settlement_trigger
优先级: P0

目标:
订单完成后自动进入 settlement_status = pending。

涉及表:
orders
order_execution_events

涉及页面:
司机完成按钮
车公司结算页
旅行社订单详情页

测试:
完成订单回归
结算状态自动触发测试

完成定义:
completed 事件后 settlement_status 自动改为 pending
车公司结算页可看到待结算订单

### TASK-P0-010 三端日历统一底层数据源
状态: todo
模块: calendar_core
优先级: P0

目标:
旅行社端、车公司端、司机端日历使用同一套底层事实。

涉及表:
orders
dispatch_assignments
order_execution_events

涉及页面:
旅行社日历
车公司日历
司机日历

测试:
同一订单跨三端显示一致性测试
跨天订单测试

完成定义:
三端日历统一由 orders + dispatch_assignments + order_execution_events 供数
显示状态与时间线一致

### TASK-P0-011 平台监控统一读取 orders 当前事实
状态: todo
模块: platform_monitoring
优先级: P0

目标:
平台端统一读取 orders 当前事实，避免拼凑多处状态。

涉及表:
orders
order_execution_events

涉及页面:
平台监控页
平台治理页

测试:
平台监控状态准确性测试

完成定义:
平台列表页统一读取 current_status/settlement_status
时间线从 order_execution_events 读取

### TASK-P0-012 订单动作状态机补完整体闭环
状态: todo
模块: workflow_guard
优先级: P0

目标:
保证发布 -> 接单 -> 派车 -> 执行 -> 完成 -> 结算的状态机闭环。

涉及表:
orders
order_pool
dispatch_assignments
order_execution_events

涉及页面:
全链路相关页面

测试:
端到端主链路回归
异常分支回归

完成定义:
非法跳状态被阻止
链路节点完整且可追踪

## P1 核心业务页面与流程

### TASK-P1-001 重构旅行社发布页字段归口
状态: todo
模块: agency_publish
优先级: P1

目标:
统一发布页字段映射，识别结果与主表字段归口一致。

涉及表:
orders
order_pool
order_execution_events

涉及页面:
旅行社发布页

测试:
单条录入
批量识别
发布测试

完成定义:
字段不再散落
发布后主表/池表/事件表一致

### TASK-P1-002 旅行社订单台账统一状态摘要
状态: todo
模块: agency_ledger
优先级: P1

目标:
台账页统一显示当前状态、执行摘要、结算摘要。

涉及表:
orders
dispatch_assignments
order_execution_events

涉及页面:
旅行社订单台账

测试:
状态筛选
详情跳转
结算摘要测试

完成定义:
台账读取 current_status/settlement_status/派车摘要
与详情页一致

### TASK-P1-003 旅行社订单详情页补完整时间线
状态: todo
模块: agency_detail
优先级: P1

目标:
详情页展示 publish/accept/assign/driver/completed 全流程时间线。

涉及表:
orders
order_pool
dispatch_assignments
order_execution_events

涉及页面:
旅行社订单详情页

测试:
时间线展示回归

完成定义:
详情页可完整查看事件时间线与派车摘要

### TASK-P1-004 旅行社日历页与 assignment/event 完全对齐
状态: todo
模块: agency_calendar
优先级: P1

目标:
旅行社日历页读取统一数据源。

涉及表:
orders
dispatch_assignments
order_execution_events

涉及页面:
旅行社日历页

测试:
拖拽/编辑/详情查看测试
跨天订单测试

完成定义:
日历块摘要与详情页一致
派车和执行进度显示正确

### TASK-P1-005 车公司订单大厅接单逻辑重构
状态: todo
模块: carrier_market
优先级: P1

目标:
订单大厅接单动作与主表/事件表一致。

涉及表:
order_pool
orders
order_execution_events

涉及页面:
订单大厅
市场大厅

测试:
接单/一口价接单回归

完成定义:
接单后进入我的订单
旅行社端和平台端同步可见

### TASK-P1-006 车公司我的订单页统一视图
状态: todo
模块: carrier_orders
优先级: P1

目标:
我的订单页统一读取 accepted/assigned/in_service/completed 状态。

涉及表:
orders
dispatch_assignments
order_execution_events

涉及页面:
车公司我的订单页

测试:
分状态查看
跳转调度
跳转执行监控

完成定义:
列表状态准确
可快速进入调度和执行页

### TASK-P1-007 调度中心正式派车动作闭环
状态: todo
模块: dispatch_center
优先级: P1

目标:
调度中心正式派车时完整写入 assignment 与 events。

涉及表:
dispatch_assignments
orders
order_execution_events
drivers
vehicles

涉及页面:
调度中心
派车页

测试:
派车/改派回归
司机任务刷新测试

完成定义:
派车成功后司机端出现任务
旅行社详情出现派车摘要

### TASK-P1-008 车公司执行监控页
状态: todo
模块: carrier_execution
优先级: P1

目标:
车公司执行监控页统一展示司机进度与异常。

涉及表:
orders
dispatch_assignments
order_execution_events

涉及页面:
车公司执行监控页

测试:
事件时间线回归
异常补录测试

完成定义:
执行页展示出发/到达/接客/完成/异常节点
可补录备注

### TASK-P1-009 车公司日历页新增
状态: todo
模块: carrier_calendar
优先级: P1

目标:
新增车公司资源调度日历页。

涉及表:
orders
dispatch_assignments
order_execution_events
drivers
vehicles

涉及页面:
车公司日历页

测试:
司机视角
车辆视角
订单视角

完成定义:
可按司机/车辆/订单切换
点击日历块可查看详情或改派

### TASK-P1-010 司机当前任务页
状态: todo
模块: driver_current
优先级: P1

目标:
司机登录后优先显示当前任务和最近即将任务。

涉及表:
driver_user_bindings
dispatch_assignments
orders
order_execution_events

涉及页面:
司机当前任务页

测试:
当前任务判断测试
未来任务排序测试

完成定义:
当前任务判断准确
展示必要订单信息

### TASK-P1-011 司机即将任务页
状态: todo
模块: driver_upcoming
优先级: P1

目标:
展示司机未来待执行任务列表。

涉及表:
dispatch_assignments
orders

涉及页面:
司机即将任务页

测试:
多任务排序测试

完成定义:
按开始时间排序展示未来任务

### TASK-P1-012 司机任务详情页
状态: todo
模块: driver_detail
优先级: P1

目标:
司机查看单张任务的完整执行信息。

涉及表:
orders
dispatch_assignments
order_execution_events

涉及页面:
司机任务详情页

测试:
详情查看测试

完成定义:
展示路线、备注、客户摘要、执行要求

### TASK-P1-013 司机进度页 / 时间线页
状态: todo
模块: driver_timeline
优先级: P1

目标:
展示当前订单的执行进度节点。

涉及表:
order_execution_events
orders

涉及页面:
司机进度页

测试:
时间线节点展示测试

完成定义:
节点与事件表一致
当前节点高亮正确

### TASK-P1-014 司机状态上报页
状态: todo
模块: driver_report_ui
优先级: P1

目标:
司机一键上报出发/到达/接客/服务中/完成/异常。

涉及表:
orders
dispatch_assignments
order_execution_events

涉及页面:
司机状态上报页

测试:
按钮上报测试
状态同步测试

完成定义:
按钮动作稳定
事件写入与主表同步成功

### TASK-P1-015 司机附件上传
状态: todo
模块: driver_attachment
优先级: P1

目标:
支持上传服务相关照片和异常图片。

涉及表:
order_execution_events

涉及页面:
司机附件上传页

测试:
图片上传测试
事件关联测试

完成定义:
图片可与事件绑定并在时间线中查看

### TASK-P1-016 司机异常应急页
状态: todo
模块: driver_emergency
优先级: P1

目标:
提供司机异常上报与应急处理入口。

涉及表:
order_execution_events
orders
vehicle_accident_records

涉及页面:
司机紧急情况页

测试:
异常上报测试

完成定义:
可记录异常说明、时间、图片
平台和车公司端可见

## P2 车公司资源系统与治理

### TASK-P2-001 司机管理页
状态: todo
模块: carrier_drivers
优先级: P2

目标:
管理司机档案、语言能力、联系方式、账号绑定。

涉及表:
drivers
driver_user_bindings

涉及页面:
司机管理页

测试:
新增/编辑司机
绑定账号测试

完成定义:
可新增编辑司机并绑定账号

### TASK-P2-002 车辆管理页
状态: todo
模块: carrier_vehicles
优先级: P2

目标:
管理车辆档案、状态、可用性、配置。

涉及表:
vehicles

涉及页面:
车辆管理页

测试:
新增/编辑车辆测试

完成定义:
车辆基础信息可维护
可标记状态

### TASK-P2-003 车辆维护保养记录表落地
状态: todo
模块: vehicle_maintenance
优先级: P2

目标:
新增车辆维护保养记录表并提供基础读写。

涉及表:
vehicle_maintenance_records
vehicles

涉及页面:
维护保养页

测试:
建表测试
新增记录测试

完成定义:
维护表创建完成
可新增和查询记录

### TASK-P2-004 车辆事故记录表落地
状态: todo
模块: vehicle_accident
优先级: P2

目标:
新增车辆事故记录表并支持异常关联。

涉及表:
vehicle_accident_records
vehicles
drivers
orders

涉及页面:
事故处理页

测试:
建表测试
事故记录测试

完成定义:
事故记录表落地
可关联司机/车辆/订单

### TASK-P2-005 司机排班 / 出勤记录
状态: todo
模块: driver_attendance
优先级: P2

目标:
新增司机出勤与排班记录能力。

涉及表:
driver_attendance_records
drivers

涉及页面:
排班管理页

测试:
新增排班测试

完成定义:
可维护司机排班/出勤数据

### TASK-P2-006 资源占用计算
状态: todo
模块: resource_busy
优先级: P2

目标:
根据 assignment 计算司机和车辆占用情况。

涉及表:
dispatch_assignments
drivers
vehicles
orders

涉及页面:
调度中心
车公司日历页

测试:
资源冲突测试

完成定义:
可标记资源占用/冲突

### TASK-P2-007 地点库审批入口（平台）
状态: todo
模块: location_library
优先级: P2

目标:
平台端提供新地点审批与收录入口。

涉及表:
地点库相关表
orders

涉及页面:
平台地点库页

测试:
新增待审地点测试

完成定义:
未知地点可进入审批流

### TASK-P2-008 资源库审批入口（平台）
状态: todo
模块: resource_library
优先级: P2

目标:
平台端管理司机/车辆资源规范化信息。

涉及表:
drivers
vehicles

涉及页面:
平台资源治理页

测试:
资源审批测试

完成定义:
平台可查看并治理资源主数据

### TASK-P2-009 平台异常治理页
状态: todo
模块: platform_abnormal
优先级: P2

目标:
统一查看异常订单、异常事件、待处理事项。

涉及表:
orders
order_execution_events
vehicle_accident_records

涉及页面:
平台异常治理页

测试:
异常筛选测试

完成定义:
平台可按状态查看和跟进异常

### TASK-P2-010 平台全局订单地图/看板
状态: todo
模块: platform_dispatch_board
优先级: P2

目标:
提供平台端全局运行订单看板。

涉及表:
orders
dispatch_assignments
order_execution_events

涉及页面:
平台调度看板

测试:
运行中订单显示测试

完成定义:
平台可查看运行中订单与进度摘要

## P3 财务系统与 Workbench 完善

### TASK-P3-001 carrier_settlements 表落地
状态: todo
模块: finance_carrier
优先级: P3

目标:
建立车公司结算记录表。

涉及表:
carrier_settlements
orders

涉及页面:
车公司结算页

测试:
建表测试
结算记录新增测试

完成定义:
carrier_settlements 建表完成并可写入

### TASK-P3-002 车公司结算页
状态: todo
模块: finance_carrier_ui
优先级: P3

目标:
展示待结算、已请款、已结算订单。

涉及表:
carrier_settlements
orders

涉及页面:
车公司结算页

测试:
状态筛选测试

完成定义:
可查看待结算与结算进度

### TASK-P3-003 旅行社付款进度摘要
状态: todo
模块: finance_agency_summary
优先级: P3

目标:
旅行社侧查看订单付款/结算进度。

涉及表:
orders
carrier_settlements

涉及页面:
旅行社详情页
旅行社订单台账

测试:
财务摘要显示测试

完成定义:
旅行社可查看付款进度摘要

### TASK-P3-004 财务事件时间线
状态: todo
模块: finance_events
优先级: P3

目标:
为结算流程补 settlement_started / settled 事件。

涉及表:
order_execution_events
carrier_settlements
orders

涉及页面:
车公司结算页
平台财务页

测试:
财务事件写入测试

完成定义:
结算动作可进入事件时间线

### TASK-P3-005 平台财务监督页
状态: todo
模块: finance_platform
优先级: P3

目标:
平台端查看全局结算状态与异常结算事项。

涉及表:
orders
carrier_settlements
order_execution_events

涉及页面:
平台财务监督页

测试:
全局结算汇总测试

完成定义:
平台可按状态查看结算进度

### TASK-P3-006 Workbench 扫描差距自动转任务
状态: todo
模块: wb_gap_to_task
优先级: P3

目标:
扫描发现的缺口可以自动生成待办任务。

涉及表:
spec_checks
dev_tasks

涉及页面:
Inspector
Task Center

测试:
差距转任务测试

完成定义:
warning/failed 检查项可一键生成任务

### TASK-P3-007 Workbench 自动任务完成度判断增强
状态: todo
模块: wb_task_check
优先级: P3

目标:
结合相关文件、相关表、测试、日志判断任务完成度。

涉及表:
dev_tasks
test_runs
repo_scan_runs
daily_dev_logs

涉及页面:
Task Center
Dashboard

测试:
完成度计算测试

完成定义:
任务完成度判断更准确

### TASK-P3-008 Workbench 任务导入/导出完善
状态: todo
模块: wb_task_io
优先级: P3

目标:
支持 markdown/json/csv 任务导入导出。

涉及表:
dev_tasks

涉及页面:
Task Center

测试:
导入导出回归测试

完成定义:
支持多格式导入导出并保留字段完整性
