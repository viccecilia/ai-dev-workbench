# SHARED_COMPONENTS

以下为本项目已经形成或正在形成的公共能力。

## locations

- owner：`repo/locations_repo.py`
- storage：`table:locations`
- 说明：地点标准名/别名/标准化能力；单一地点源
- 依赖模块：app.py, calendar_api.py, portal_agency/calendar_page.py, portal_agency/hall_page.py, portal_agency/publish_page.py, portal_agency/publish_parser.py, portal_agency/publish_staging_parser.py, portal_carrier/dashboard_page.py, repo/portal_import_service.py
- 统一约束：禁止再为 parser、hall、calendar、platform 分别新建平行地点库

## route_templates

- owner：`repo/route_templates_repo.py`
- storage：`table:route_templates`
- 说明：旅行社线路模板与复用下单能力
- 依赖模块：app.py, portal_agency/route_templates_page.py
- 统一约束：模板应复用标准地点字段，不应复制独立地点字段体系

## status_dict

- owner：`repo/status_dict.py`
- storage：`code dictionary`
- 说明：全局状态文本/码值映射与事件->执行态映射
- 依赖模块：repo/dispatch_assignment_repo_fix.py, repo/driver_portal_repo_fix.py
- 统一约束：不得各 portal 再各自硬编码一套状态字典

## order_parse_staging

- owner：`repo/order_parse_staging_repo.py`
- storage：`table:order_parse_staging`
- 说明：批量识别后的人工确认缓冲层
- 依赖模块：portal_agency/staging_review_page.py, portal_agency/publish_page.py
- 统一约束：staging 应继续作为解析缓冲，不应再新增第二个临时审核表

## order_v2_schema

- owner：`repo/order_v2_import_repo.py`
- storage：`tables:orders_main/orders_transfer_ext/orders_charter_ext`
- 说明：结构化订单主表 + 类型扩展表
- 依赖模块：repo/order_v2_import_repo.py
- 统一约束：若继续推进 v2，应从这里收敛，不要再造第三套主表

## order_marketplace

- owner：`repo/order_pool_repo.py`
- storage：`table:order_pool`
- 说明：市场大厅、接单状态、价格变化
- 依赖模块：portal_agency/hall_page.py, portal_carrier/dashboard_page.py, portal_carrier/marketplace_page.py, portal_carrier/my_orders_page.py
- 统一约束：大厅链路应统一使用此表，不要再建平行 marketplace 表

## dispatch_assignment

- owner：`repo/dispatch_assignment_repo_fix.py`
- storage：`table:dispatch_assignments`
- 说明：接单后司机/车辆/导游分配中心
- 依赖模块：portal_carrier/dispatch_page.py, repo/driver_portal_repo_fix.py
- 统一约束：派车链路应围绕 dispatch_assignments 收敛

## order_execution

- owner：`repo/order_execution_repo.py`
- storage：`tables:order_execution_events/order_execution_photos`
- 说明：执行事件与照片回传
- 依赖模块：dispatch_calendar/order_detail.py, dispatch_center/page.py, portal_carrier/execution_page.py, portal_driver/status_page.py, portal_driver/upload_page.py, portal_driver/emergency_page.py
- 统一约束：事件日志与订单当前状态需保持单点回写

## vehicle_location

- owner：`repo/vehicle_location_repo.py`
- storage：`table:vehicle_locations`
- 说明：车辆实时位置与地图展示
- 依赖模块：portal_carrier/map_page.py
- 统一约束：地图端统一读 vehicle_locations，不再复制独立定位表

## portal_shell

- owner：`ui/inject.py`
- storage：`ui shared`
- 说明：统一四端 shell、主题、容器层级
- 依赖模块：portal_agency/main.py, portal_agency/publish_page.py, portal_agency/hall_page.py, portal_agency/calendar_page.py
- 统一约束：避免每个页面重复注入一套分叉 CSS
