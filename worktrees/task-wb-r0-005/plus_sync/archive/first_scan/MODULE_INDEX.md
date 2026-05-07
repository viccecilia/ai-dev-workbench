# MODULE_INDEX

以下仅列出压缩包中真实存在、且与当前业务主链路直接相关的模块路径。

## root

- `app.py` — 应用入口；负责登录、角色路由、初始化共享表与 portal 跳转
- `calendar_api.py` — 日历侧的 API/桥接入口，供 agency calendar / blank click / stub 创建联动

## shared

- `repo/db.py` — 数据库选路、连接与 init_db；定义大量基础表与兼容性补列逻辑
- `repo/auth_repo.py` — 用户读取、角色字段兼容、创建或更新账号
- `repo/company_repo.py` — companies 表维护与公司资料读取
- `repo/role_repo.py` — 用户-公司默认角色/归属关系
- `repo/orders_repo.py` — quick_orders / orders 的增删改查、软删恢复、时间兜底
- `repo/order_pool_repo.py` — 订单池大厅查询、接单、一口价、降价等交易动作
- `repo/order_parse_staging_repo.py` — order_parse_staging 的写入、查询、修改、删除
- `repo/order_v2_import_repo.py` — staging 确认后写入 orders_main + transfer/charter 扩展表
- `repo/order_execution_repo.py` — 执行事件与执行照片的记录、读取、状态回写
- `repo/dispatch_assignment_repo.py` — 分配候选、司机车辆可用性、派车写入
- `repo/dispatch_assignment_repo_fix.py` — 分配链路修正版，联动 order_pool / orders / execution event
- `repo/driver_portal_repo.py` — 司机端订单读取与事件提交的基础版本
- `repo/driver_portal_repo_fix.py` — 司机端修正版：按 dispatch_assignments 拉单并推进执行状态
- `repo/locations_repo.py` — 地点库导入、别名索引、地点/日期/时间标准化
- `repo/route_templates_repo.py` — 旅行社线路模板的 schema 与 CRUD
- `repo/vehicle_location_repo.py` — 车辆位置上传与最新点位查询
- `repo/order_attachments_repo.py` — 订单附件 schema 与文件元数据
- `repo/portal_import_service.py` — 司机/车辆/地点批量导入预览与写库桥
- `repo/status_dict.py` — 预订、执行、池状态、结算状态字典与事件映射
- `ui/inject.py` — 共享 portal 注入样式与 shell
- `ui/page_css.py` — 页面级 CSS
- `ui/theme_css.py` — 主题色/CSS
- `ui/theme_tokens.py` — 主题 token

## core

- `core/parser.py` — 原始文本订单解析（早期 quick/orders 方向）
- `core/matcher.py` — 基于地点 aliases 的模糊匹配
- `core/pairing.py` — 排序与自动配对辅助
- `core/permission_service.py` — 角色归一化与权限辅助

## dispatch_calendar

- `dispatch_calendar/page.py` — 日历页入口、订单/quick order 编辑与创建
- `dispatch_calendar/timeline.py` — 时间轴渲染、跨日块拆分、tooltip/pin/blank click 逻辑
- `dispatch_calendar/order_detail.py` — 订单详情与执行事件/照片侧栏
- `dispatch_calendar/dialogs.py` — quick stub 创建、弹窗辅助
- `dispatch_calendar/data.py` — 日历数据提取与拼装

## agency

- `portal_agency/main.py` — 旅行社端 one-page shell；串接 dashboard / publish / hall / finance
- `portal_agency/dashboard_page.py` — 旅行社仪表盘
- `portal_agency/publish_page.py` — 订单录入、批量识别、草稿/发布主页面
- `portal_agency/publish_staging_parser.py` — 批量文本识别；强依赖 locations alias index
- `portal_agency/publish_parser.py` — 旅行社端解析补充与 fallback
- `portal_agency/publish_orders_bridge.py` — 开发态桥接：把发布结果同步写入 orders / order_pool
- `portal_agency/staging_review_page.py` — staging 结果人工审核
- `portal_agency/hall_page.py` — 订单大厅：我的订单 / 市场大厅 / 查询筛选
- `portal_agency/calendar_page.py` — 旅行社日历页
- `portal_agency/calendar_timeline.py` — 旅行社端嵌入式日历时间轴 HTML
- `portal_agency/finance_page.py` — 旅行社结算页
- `portal_agency/route_templates_page.py` — 线路模板维护页

## carrier

- `portal_carrier/main.py` — 车公司端入口与多页面切换
- `portal_carrier/dashboard_page.py` — 车公司 dashboard，含订单池/地点目录摘要
- `portal_carrier/marketplace_page.py` — 车公司抢单大厅
- `portal_carrier/my_orders_page.py` — 车公司已接订单列表
- `portal_carrier/dispatch_page.py` — 订单分配司机/车辆
- `portal_carrier/execution_page.py` — 执行跟踪与事件查看
- `portal_carrier/fleet_page.py` — 车辆管理
- `portal_carrier/driver_page.py` — 司机管理
- `portal_carrier/map_page.py` — 车辆地图，读取 vehicle_locations
- `portal_carrier/settlement_page.py` — 车公司结算页

## driver

- `portal_driver/main.py` — 司机端入口
- `portal_driver/current_order_page.py` — 当前订单
- `portal_driver/upcoming_orders_page.py` — 即将订单
- `portal_driver/order_detail_page.py` — 司机端订单详情
- `portal_driver/status_page.py` — 司机上报状态
- `portal_driver/upload_page.py` — 司机上传照片
- `portal_driver/emergency_page.py` — 司机异常/应急上报

## platform

- `portal_platform/main.py` — 平台端入口与多页面切换
- `portal_platform/dashboard_page.py` — 平台总览
- `portal_platform/live_monitor_page.py` — 执行监控
- `portal_platform/settlement_monitor_page.py` — 结算监控
- `portal_platform/location_review_page.py` — 地点审核页；当前仅读 locations 并尝试识别 review 字段
- `portal_platform/resource_audit_page.py` — 资源审计
- `portal_platform/risk_control_page.py` — 风控统计
- `portal_platform/dispute_page.py` — 争议中心
- `portal_platform/rule_center_page.py` — 规则中心
- `portal_platform/audit_log_page.py` — 审计日志
