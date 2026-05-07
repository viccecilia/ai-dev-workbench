# FLOW_INDEX

以下流程基于真实代码路径归纳，不使用虚构模块。

## 旅行社批量识别 -> staging -> 结构化订单

- flow_code：`agency_batch_parse_v2`
- 模块链：`portal_agency/publish_page.py -> portal_agency/publish_staging_parser.py -> repo/order_parse_staging_repo.py -> repo/order_v2_import_repo.py`
- 数据链：`raw text -> order_parse_staging -> orders_main -> orders_transfer_ext/orders_charter_ext`
- 当前状态：已存在但未完全成为全站唯一主链路

## 旅行社发布 -> orders/order_pool

- flow_code：`agency_publish_legacy`
- 模块链：`portal_agency/publish_page.py -> portal_agency/publish_orders_bridge.py`
- 数据链：`form/batch rows -> orders -> order_pool`
- 当前状态：当前业务页主用链路之一；与 v2 并存

## 旅行社订单大厅浏览

- flow_code：`agency_hall_marketplace`
- 模块链：`portal_agency/hall_page.py -> repo/order_pool_repo.py`
- 数据链：`orders + order_pool 查询、筛选、展示`
- 当前状态：实际已接通

## 车公司接单

- flow_code：`carrier_accept_order`
- 模块链：`portal_carrier/marketplace_page.py -> repo/order_pool_repo.py`
- 数据链：`order_pool status/current_price/winner_carrier_* 更新`
- 当前状态：实际已接通

## 车公司派车派司机

- flow_code：`carrier_dispatch_assignment`
- 模块链：`portal_carrier/dispatch_page.py -> repo/dispatch_assignment_repo_fix.py`
- 数据链：`dispatch_assignments 写入 + orders / order_pool 状态联动 + execution event append`
- 当前状态：存在修正版，建议以 fix 版为准

## 司机执行回传

- flow_code：`driver_execute_service`
- 模块链：`portal_driver/status_page.py / upload_page.py / emergency_page.py -> repo/driver_portal_repo_fix.py / repo/order_execution_repo.py`
- 数据链：`dispatch_assignments 取单 -> order_execution_events/photos -> orders.execution_status/status_main`
- 当前状态：已具备主链路雏形

## 日历调度查看/编辑

- flow_code：`calendar_dispatch_view`
- 模块链：`dispatch_calendar/page.py -> dispatch_calendar/timeline.py -> repo/orders_repo.py`
- 数据链：`orders / quick_orders 渲染到 calendar timeline，支持创建和编辑`
- 当前状态：已接通但仍带兼容/兜底逻辑

## 平台地点审核

- flow_code：`platform_location_review`
- 模块链：`portal_platform/location_review_page.py -> locations`
- 数据链：`locations 列表审阅`
- 当前状态：页面存在，但 locations 表尚无完整 review 字段闭环
