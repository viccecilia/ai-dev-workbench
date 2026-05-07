# MODULE_INDEX

## MOD-0001 | app
- 类型: python
- 路径: `app.py`
- 摘要: 模块 app.py，类型 python；函数 54 个；使用表 __future__, auth_tokens, companies, core, datetime, dispatch_calendar, dispatch_center, drivers, excel, locations, order_notes, orders, pathlib, portal_agency, portal_carrier, portal_driver, portal_platform, quick_orders, repo, st_aggrid, urllib, user_company_roles, users, vehicles。
- 风险: 可能涉及订单编号与主键口径；涉及全局地点能力

## MOD-0002 | calendar_api
- 类型: python
- 路径: `calendar_api.py`
- 摘要: 模块 calendar_api.py，类型 python；函数 9 个；使用表 __future__, datetime, dispatch_calendar, flask, flask_cors, locations, orders, repo。
- 风险: 涉及全局地点能力

## MOD-0003 | check_db
- 类型: python
- 路径: `check_db.py`
- 摘要: 模块 check_db.py，类型 python；函数 0 个；使用表 无明显表引用。
- 风险: 无

## MOD-0004 | orders_repo_additions
- 类型: repo
- 路径: `orders_repo_additions.py`
- 摘要: 模块 orders_repo_additions.py，类型 repo；函数 7 个；使用表 datetime, orders。
- 风险: 无

## MOD-0005 | test
- 类型: python
- 路径: `test.py`
- 摘要: 模块 test.py，类型 python；函数 0 个；使用表 无明显表引用。
- 风险: 无

## MOD-0006 | test1
- 类型: python
- 路径: `test1.py`
- 摘要: 模块 test1.py，类型 python；函数 0 个；使用表 orders, repo。
- 风险: 无

## MOD-0007 | tmp_portal_patch
- 类型: page
- 路径: `tmp_portal_patch.py`
- 摘要: 模块 tmp_portal_patch.py，类型 page；函数 0 个；使用表 __future__, datetime, order_pool, orders, pathlib, repo, typing。
- 风险: 可能涉及订单编号与主键口径

## MOD-0008 | __init__
- 类型: python
- 路径: `__init__.py`
- 摘要: 模块 __init__.py，类型 python；函数 0 个；使用表 无明显表引用。
- 风险: 无

## MOD-0009 | component
- 类型: python
- 路径: `calendar_bridge/component.py`
- 摘要: 模块 component.py，类型 python；函数 1 个；使用表 无明显表引用。
- 风险: 无

## MOD-0010 | __init__
- 类型: python
- 路径: `calendar_bridge/__init__.py`
- 摘要: 模块 __init__.py，类型 python；函数 0 个；使用表 无明显表引用。
- 风险: 无

## MOD-0011 | agency_matcher
- 类型: python
- 路径: `core/agency_matcher.py`
- 摘要: 模块 agency_matcher.py，类型 python；函数 26 个；使用表 __future__, collections, datetime, orders, route_templates, typing。
- 风险: 无

## MOD-0012 | matcher
- 类型: python
- 路径: `core/matcher.py`
- 摘要: 模块 matcher.py，类型 python；函数 1 个；使用表 difflib。
- 风险: 无

## MOD-0013 | pairing
- 类型: python
- 路径: `core/pairing.py`
- 摘要: 模块 pairing.py，类型 python；函数 4 个；使用表 __future__, dataclasses, datetime, typing。
- 风险: 无

## MOD-0014 | parser
- 类型: python
- 路径: `core/parser.py`
- 摘要: 模块 parser.py，类型 python；函数 7 个；使用表 datetime, locations, orders。
- 风险: 涉及全局地点能力

## MOD-0015 | permission_service
- 类型: service
- 路径: `core/permission_service.py`
- 摘要: 模块 permission_service.py，类型 service；函数 5 个；使用表 __future__。
- 风险: 无

## MOD-0016 | utils
- 类型: python
- 路径: `core/utils.py`
- 摘要: 模块 utils.py，类型 python；函数 5 个；使用表 datetime。
- 风险: 无

## MOD-0017 | calendar_api
- 类型: python
- 路径: `dispatch_calendar/calendar_api.py`
- 摘要: 模块 calendar_api.py，类型 python；函数 4 个；使用表 __future__, datetime, dispatch_calendar, flask, flask_cors, orders, repo。
- 风险: 无

## MOD-0018 | common
- 类型: python
- 路径: `dispatch_calendar/common.py`
- 摘要: 模块 common.py，类型 python；函数 3 个；使用表 __future__, typing, urllib。
- 风险: 无

## MOD-0019 | controller
- 类型: python
- 路径: `dispatch_calendar/controller.py`
- 摘要: 模块 controller.py，类型 python；函数 2 个；使用表 __future__, datetime, orders, typing。
- 风险: 可能涉及订单编号与主键口径

## MOD-0020 | data
- 类型: python
- 路径: `dispatch_calendar/data.py`
- 摘要: 模块 data.py，类型 python；函数 7 个；使用表 __future__, dataclasses, datetime, orders, typing, vehicles。
- 风险: 无

## MOD-0021 | dialogs
- 类型: python
- 路径: `dispatch_calendar/dialogs.py`
- 摘要: 模块 dialogs.py，类型 python；函数 3 个；使用表 __future__, datetime, orders, quick_orders, typing。
- 风险: 无

## MOD-0022 | js_css
- 类型: python
- 路径: `dispatch_calendar/js_css.py`
- 摘要: 模块 js_css.py，类型 python；函数 2 个；使用表 __future__。
- 风险: 无

## MOD-0023 | order_detail
- 类型: python
- 路径: `dispatch_calendar/order_detail.py`
- 摘要: 模块 order_detail.py，类型 python；函数 7 个；使用表 __future__, datetime, drivers, orders, pathlib, repo, typing, vehicles。
- 风险: 可能涉及订单编号与主键口径

## MOD-0024 | page
- 类型: page
- 路径: `dispatch_calendar/page.py`
- 摘要: 模块 page.py，类型 page；函数 12 个；使用表 __future__, datetime, drivers, locations, orders, quick_orders, repo, typing, vehicles。
- 风险: 可能涉及订单编号与主键口径；涉及全局地点能力

## MOD-0025 | peek
- 类型: python
- 路径: `dispatch_calendar/peek.py`
- 摘要: 模块 peek.py，类型 python；函数 3 个；使用表 __future__, drivers, locations, orders, typing, vehicles。
- 风险: 可能涉及订单编号与主键口径；涉及全局地点能力

## MOD-0026 | render_block
- 类型: python
- 路径: `dispatch_calendar/render_block.py`
- 摘要: 模块 render_block.py，类型 python；函数 1 个；使用表 __future__, orders, typing。
- 风险: 可能涉及订单编号与主键口径

## MOD-0027 | state
- 类型: python
- 路径: `dispatch_calendar/state.py`
- 摘要: 模块 state.py，类型 python；函数 0 个；使用表 __future__, dataclasses, datetime, orders, typing。
- 风险: 无

## MOD-0028 | status
- 类型: python
- 路径: `dispatch_calendar/status.py`
- 摘要: 模块 status.py，类型 python；函数 1 个；使用表 __future__, datetime, typing。
- 风险: 无

## MOD-0029 | table
- 类型: python
- 路径: `dispatch_calendar/table.py`
- 摘要: 模块 table.py，类型 python；函数 1 个；使用表 __future__, datetime, orders, typing, vehicles。
- 风险: 无

## MOD-0030 | timeline - backup
- 类型: python
- 路径: `dispatch_calendar/timeline - backup.py`
- 摘要: 模块 timeline - backup.py，类型 python；函数 3 个；使用表 __future__, datetime, drivers, orders, typing, urllib, vehicles。
- 风险: 可能涉及订单编号与主键口径

## MOD-0031 | timeline
- 类型: python
- 路径: `dispatch_calendar/timeline.py`
- 摘要: 模块 timeline.py，类型 python；函数 3 个；使用表 __future__, datetime, drivers, locations, orders, typing, urllib, vehicles。
- 风险: 可能涉及订单编号与主键口径；涉及全局地点能力

## MOD-0032 | timeutils
- 类型: python
- 路径: `dispatch_calendar/timeutils.py`
- 摘要: 模块 timeutils.py，类型 python；函数 4 个；使用表 __future__, datetime, typing。
- 风险: 无

## MOD-0033 | page
- 类型: page
- 路径: `dispatch_center/page.py`
- 摘要: 模块 page.py，类型 page；函数 8 个；使用表 __future__, order_execution_photos, orders, pathlib, repo, typing。
- 风险: 可能涉及订单编号与主键口径

## MOD-0034 | calendar_api
- 类型: page
- 路径: `portal_agency/calendar_api.py`
- 摘要: 模块 calendar_api.py，类型 page；函数 0 个；使用表 __future__, calendar_api。
- 风险: 无

## MOD-0035 | calendar_page - 满意版本
- 类型: page
- 路径: `portal_agency/calendar_page - 满意版本.py`
- 摘要: 模块 calendar_page - 满意版本.py，类型 page；函数 31 个；使用表 __future__, datetime, locations, orders, portal_agency, repo, typing, urllib。
- 风险: 可能涉及订单编号与主键口径；涉及全局地点能力

## MOD-0036 | calendar_page
- 类型: page
- 路径: `portal_agency/calendar_page.py`
- 摘要: 模块 calendar_page.py，类型 page；函数 31 个；使用表 __future__, datetime, locations, orders, portal_agency, repo, typing, ui, urllib。
- 风险: 可能涉及订单编号与主键口径；涉及全局地点能力

## MOD-0037 | calendar_timeline
- 类型: page
- 路径: `portal_agency/calendar_timeline.py`
- 摘要: 模块 calendar_timeline.py，类型 page；函数 15 个；使用表 __future__, datetime, orders, typing。
- 风险: 可能涉及订单编号与主键口径

## MOD-0038 | dashboard_page
- 类型: page
- 路径: `portal_agency/dashboard_page.py`
- 摘要: 模块 dashboard_page.py，类型 page；函数 14 个；使用表 __future__, html, order_pool, orders。
- 风险: 无

## MOD-0039 | finance_page
- 类型: page
- 路径: `portal_agency/finance_page.py`
- 摘要: 模块 finance_page.py，类型 page；函数 7 个；使用表 __future__, agency_settlement_records, orders。
- 风险: 可能涉及订单编号与主键口径

## MOD-0040 | hall_page
- 类型: page
- 路径: `portal_agency/hall_page.py`
- 摘要: 模块 hall_page.py，类型 page；函数 30 个；使用表 __future__, datetime, html, locations, order_pool, orders, repo, ui, urllib。
- 风险: 可能涉及订单编号与主键口径；涉及全局地点能力

## MOD-0041 | main
- 类型: page
- 路径: `portal_agency/main.py`
- 摘要: 模块 main.py，类型 page；函数 16 个；使用表 __future__, calendar_api, companies, html, portal_agency, ui, urllib, user_company_roles, werkzeug。
- 风险: 无

## MOD-0042 | main0413
- 类型: page
- 路径: `portal_agency/main0413.py`
- 摘要: 模块 main0413.py，类型 page；函数 27 个；使用表 __future__, calendar_api, companies, html, order_pool, orders, portal_agency, ui, urllib, user_company_roles, werkzeug。
- 风险: 无

## MOD-0043 | portal_shell_v2
- 类型: page
- 路径: `portal_agency/portal_shell_v2.py`
- 摘要: 模块 portal_shell_v2.py，类型 page；函数 1 个；使用表 orders。
- 风险: 无

## MOD-0044 | publish_constants
- 类型: page
- 路径: `portal_agency/publish_constants.py`
- 摘要: 模块 publish_constants.py，类型 page；函数 0 个；使用表 无明显表引用。
- 风险: 无

## MOD-0045 | publish_grid
- 类型: page
- 路径: `portal_agency/publish_grid.py`
- 摘要: 模块 publish_grid.py，类型 page；函数 5 个；使用表 orders, st_aggrid。
- 风险: 无

## MOD-0046 | publish_orders_bridge
- 类型: page
- 路径: `portal_agency/publish_orders_bridge.py`
- 摘要: 模块 publish_orders_bridge.py，类型 page；函数 11 个；使用表 __future__, datetime, order_pool, orders, typing。
- 风险: 可能涉及订单编号与主键口径

## MOD-0047 | publish_page
- 类型: page
- 路径: `portal_agency/publish_page.py`
- 摘要: 模块 publish_page.py，类型 page；函数 83 个；使用表 __future__, datetime, locations, order_pool, orders, portal_agency, repo, st_aggrid, typing, ui。
- 风险: 可能涉及订单编号与主键口径；涉及全局地点能力

## MOD-0048 | publish_parser
- 类型: page
- 路径: `portal_agency/publish_parser.py`
- 摘要: 模块 publish_parser.py，类型 page；函数 4 个；使用表 locations, orders, repo。
- 风险: 涉及全局地点能力

## MOD-0049 | publish_staging_parser
- 类型: page
- 路径: `portal_agency/publish_staging_parser.py`
- 摘要: 模块 publish_staging_parser.py，类型 page；函数 40 个；使用表 __future__, locations, repo, typing。
- 风险: 涉及全局地点能力

## MOD-0050 | publish_ui
- 类型: page
- 路径: `portal_agency/publish_ui.py`
- 摘要: 模块 publish_ui.py，类型 page；函数 3 个；使用表 无明显表引用。
- 风险: 无

## MOD-0051 | publish_utils
- 类型: page
- 路径: `portal_agency/publish_utils.py`
- 摘要: 模块 publish_utils.py，类型 page；函数 29 个；使用表 core, locations, orders, typing。
- 风险: 涉及全局地点能力

## MOD-0052 | route_templates_page
- 类型: page
- 路径: `portal_agency/route_templates_page.py`
- 摘要: 模块 route_templates_page.py，类型 page；函数 1 个；使用表 __future__, repo。
- 风险: 无

## MOD-0053 | staging_review_page
- 类型: page
- 路径: `portal_agency/staging_review_page.py`
- 摘要: 模块 staging_review_page.py，类型 page；函数 14 个；使用表 __future__, orders, repo, st_aggrid。
- 风险: 无

## MOD-0054 | carrier_portal_streamlit_skeleton
- 类型: page
- 路径: `portal_carrier/carrier_portal_streamlit_skeleton.py`
- 摘要: 模块 carrier_portal_streamlit_skeleton.py，类型 page；函数 19 个；使用表 drivers, orders, pathlib, vehicles。
- 风险: 无

## MOD-0055 | components
- 类型: page
- 路径: `portal_carrier/components.py`
- 摘要: 模块 components.py，类型 page；函数 0 个；使用表 __future__, html, typing。
- 风险: 无

## MOD-0056 | dashboard_page
- 类型: page
- 路径: `portal_carrier/dashboard_page.py`
- 摘要: 模块 dashboard_page.py，类型 page；函数 0 个；使用表 __future__, locations, order_pool, orders, portal_carrier, repo, vehicles。
- 风险: 涉及全局地点能力

## MOD-0057 | dispatch_page
- 类型: page
- 路径: `portal_carrier/dispatch_page.py`
- 摘要: 模块 dispatch_page.py，类型 page；函数 0 个；使用表 __future__, drivers, orders, portal_carrier, repo, vehicles。
- 风险: 无

## MOD-0058 | driver_page
- 类型: page
- 路径: `portal_carrier/driver_page.py`
- 摘要: 模块 driver_page.py，类型 page；函数 2 个；使用表 __future__, drivers, portal_carrier, repo。
- 风险: 无

## MOD-0059 | execution_page
- 类型: page
- 路径: `portal_carrier/execution_page.py`
- 摘要: 模块 execution_page.py，类型 page；函数 1 个；使用表 __future__, order_execution_events, portal_carrier, repo。
- 风险: 无

## MOD-0060 | fleet_page
- 类型: page
- 路径: `portal_carrier/fleet_page.py`
- 摘要: 模块 fleet_page.py，类型 page；函数 2 个；使用表 __future__, portal_carrier, repo, vehicles。
- 风险: 无

## MOD-0061 | import_page
- 类型: page
- 路径: `portal_carrier/import_page.py`
- 摘要: 模块 import_page.py，类型 page；函数 1 个；使用表 __future__, drivers, locations, pathlib, portal_carrier, repo, vehicles。
- 风险: 涉及全局地点能力

## MOD-0062 | main
- 类型: page
- 路径: `portal_carrier/main.py`
- 摘要: 模块 main.py，类型 page；函数 8 个；使用表 __future__, html, orders, portal_carrier, urllib。
- 风险: 无

## MOD-0063 | map_page
- 类型: page
- 路径: `portal_carrier/map_page.py`
- 摘要: 模块 map_page.py，类型 page；函数 1 个；使用表 __future__, locations, portal_carrier, repo。
- 风险: 涉及全局地点能力

## MOD-0064 | marketplace_page
- 类型: page
- 路径: `portal_carrier/marketplace_page.py`
- 摘要: 模块 marketplace_page.py，类型 page；函数 6 个；使用表 __future__, datetime, html, order_pool, orders, portal_carrier, repo, urllib。
- 风险: 无

## MOD-0065 | my_orders_page
- 类型: page
- 路径: `portal_carrier/my_orders_page.py`
- 摘要: 模块 my_orders_page.py，类型 page；函数 2 个；使用表 __future__, datetime, order_pool, orders, portal_carrier, repo。
- 风险: 无

## MOD-0066 | settings_page
- 类型: page
- 路径: `portal_carrier/settings_page.py`
- 摘要: 模块 settings_page.py，类型 page；函数 1 个；使用表 __future__, portal_carrier。
- 风险: 无

## MOD-0067 | settlement_page
- 类型: page
- 路径: `portal_carrier/settlement_page.py`
- 摘要: 模块 settlement_page.py，类型 page；函数 2 个；使用表 __future__, carrier_settlements, orders, portal_carrier, repo。
- 风险: 无

## MOD-0068 | styles
- 类型: page
- 路径: `portal_carrier/styles.py`
- 摘要: 模块 styles.py，类型 page；函数 1 个；使用表 __future__。
- 风险: 无

## MOD-0069 | utils
- 类型: page
- 路径: `portal_carrier/utils.py`
- 摘要: 模块 utils.py，类型 page；函数 0 个；使用表 __future__, typing。
- 风险: 无

## MOD-0070 | components
- 类型: page
- 路径: `portal_driver/components.py`
- 摘要: 模块 components.py，类型 page；函数 0 个；使用表 __future__, html。
- 风险: 无

## MOD-0071 | current_order_page
- 类型: page
- 路径: `portal_driver/current_order_page.py`
- 摘要: 模块 current_order_page.py，类型 page；函数 0 个；使用表 __future__, portal_driver, repo。
- 风险: 无

## MOD-0072 | emergency_page
- 类型: page
- 路径: `portal_driver/emergency_page.py`
- 摘要: 模块 emergency_page.py，类型 page；函数 2 个；使用表 __future__, portal_driver, repo。
- 风险: 无

## MOD-0073 | main
- 类型: page
- 路径: `portal_driver/main.py`
- 摘要: 模块 main.py，类型 page；函数 0 个；使用表 __future__, html, orders, portal_driver, urllib。
- 风险: 无

## MOD-0074 | order_detail_page
- 类型: page
- 路径: `portal_driver/order_detail_page.py`
- 摘要: 模块 order_detail_page.py，类型 page；函数 0 个；使用表 __future__, portal_driver, repo。
- 风险: 无

## MOD-0075 | profile_page
- 类型: page
- 路径: `portal_driver/profile_page.py`
- 摘要: 模块 profile_page.py，类型 page；函数 0 个；使用表 __future__, portal_driver, repo。
- 风险: 无

## MOD-0076 | progress_page
- 类型: page
- 路径: `portal_driver/progress_page.py`
- 摘要: 模块 progress_page.py，类型 page；函数 0 个；使用表 __future__, portal_driver, repo。
- 风险: 无

## MOD-0077 | status_page
- 类型: page
- 路径: `portal_driver/status_page.py`
- 摘要: 模块 status_page.py，类型 page；函数 1 个；使用表 __future__, portal_driver, repo。
- 风险: 无

## MOD-0078 | styles
- 类型: page
- 路径: `portal_driver/styles.py`
- 摘要: 模块 styles.py，类型 page；函数 0 个；使用表 __future__。
- 风险: 无

## MOD-0079 | upcoming_orders_page
- 类型: page
- 路径: `portal_driver/upcoming_orders_page.py`
- 摘要: 模块 upcoming_orders_page.py，类型 page；函数 0 个；使用表 __future__, orders, portal_driver, repo。
- 风险: 无

## MOD-0080 | upload_page
- 类型: page
- 路径: `portal_driver/upload_page.py`
- 摘要: 模块 upload_page.py，类型 page；函数 1 个；使用表 __future__, portal_driver, repo。
- 风险: 无

## MOD-0081 | utils
- 类型: page
- 路径: `portal_driver/utils.py`
- 摘要: 模块 utils.py，类型 page；函数 3 个；使用表 __future__, typing。
- 风险: 无

## MOD-0082 | audit_log_page
- 类型: page
- 路径: `portal_platform/audit_log_page.py`
- 摘要: 模块 audit_log_page.py，类型 page；函数 1 个；使用表 __future__, order_execution_events, portal_platform。
- 风险: 无

## MOD-0083 | dashboard_page
- 类型: page
- 路径: `portal_platform/dashboard_page.py`
- 摘要: 模块 dashboard_page.py，类型 page；函数 1 个；使用表 __future__, locations, order_execution_events, orders, portal_platform。
- 风险: 涉及全局地点能力

## MOD-0084 | data
- 类型: page
- 路径: `portal_platform/data.py`
- 摘要: 模块 data.py，类型 page；函数 4 个；使用表 __future__, typing。
- 风险: 无

## MOD-0085 | dispute_page
- 类型: page
- 路径: `portal_platform/dispute_page.py`
- 摘要: 模块 dispute_page.py，类型 page；函数 1 个；使用表 __future__, orders, portal_platform。
- 风险: 无

## MOD-0086 | live_monitor_page
- 类型: page
- 路径: `portal_platform/live_monitor_page.py`
- 摘要: 模块 live_monitor_page.py，类型 page；函数 1 个；使用表 __future__, orders, portal_platform。
- 风险: 无

## MOD-0087 | location_review_page
- 类型: page
- 路径: `portal_platform/location_review_page.py`
- 摘要: 模块 location_review_page.py，类型 page；函数 1 个；使用表 __future__, locations, portal_platform。
- 风险: 涉及全局地点能力

## MOD-0088 | main
- 类型: page
- 路径: `portal_platform/main.py`
- 摘要: 模块 main.py，类型 page；函数 8 个；使用表 __future__, html, portal_platform, urllib。
- 风险: 无

## MOD-0089 | resource_audit_page
- 类型: page
- 路径: `portal_platform/resource_audit_page.py`
- 摘要: 模块 resource_audit_page.py，类型 page；函数 1 个；使用表 __future__, companies, drivers, locations, portal_platform, vehicles。
- 风险: 涉及全局地点能力

## MOD-0090 | risk_control_page
- 类型: page
- 路径: `portal_platform/risk_control_page.py`
- 摘要: 模块 risk_control_page.py，类型 page；函数 1 个；使用表 __future__, order_execution_events, portal_platform。
- 风险: 无

## MOD-0091 | rule_center_page
- 类型: page
- 路径: `portal_platform/rule_center_page.py`
- 摘要: 模块 rule_center_page.py，类型 page；函数 1 个；使用表 __future__。
- 风险: 无

## MOD-0092 | settlement_monitor_page
- 类型: page
- 路径: `portal_platform/settlement_monitor_page.py`
- 摘要: 模块 settlement_monitor_page.py，类型 page；函数 1 个；使用表 __future__, orders, portal_platform。
- 风险: 无

## MOD-0093 | styles
- 类型: page
- 路径: `portal_platform/styles.py`
- 摘要: 模块 styles.py，类型 page；函数 1 个；使用表 __future__。
- 风险: 无

## MOD-0094 | auth_repo
- 类型: repo
- 路径: `repo/auth_repo.py`
- 摘要: 模块 auth_repo.py，类型 repo；函数 8 个；使用表 __future__, datetime, users。
- 风险: 无

## MOD-0095 | company_repo
- 类型: repo
- 路径: `repo/company_repo.py`
- 摘要: 模块 company_repo.py，类型 repo；函数 7 个；使用表 __future__, companies, datetime。
- 风险: 无

## MOD-0096 | db
- 类型: repo
- 路径: `repo/db.py`
- 摘要: 模块 db.py，类型 repo；函数 5 个；使用表 dispatch_assignments, drivers, locations, order_execution_events, order_pool, orders, pathlib, vehicles。
- 风险: 可能涉及订单编号与主键口径；涉及派车主链路；涉及全局地点能力

## MOD-0097 | dispatch_assignment_repo
- 类型: repo
- 路径: `repo/dispatch_assignment_repo.py`
- 摘要: 模块 dispatch_assignment_repo.py，类型 repo；函数 8 个；使用表 __future__, datetime, drivers, order_execution_events, order_pool, orders, repo, sqlite_master, typing, vehicles。
- 风险: 无

## MOD-0098 | dispatch_assignment_repo_fix
- 类型: repo
- 路径: `repo/dispatch_assignment_repo_fix.py`
- 摘要: 模块 dispatch_assignment_repo_fix.py，类型 repo；函数 9 个；使用表 __future__, datetime, dispatch_assignments, drivers, order_execution_events, order_pool, orders, repo, sqlite_master, typing, vehicles。
- 风险: 可能涉及订单编号与主键口径；涉及派车主链路

## MOD-0099 | dispatch_center_repo
- 类型: repo
- 路径: `repo/dispatch_center_repo.py`
- 摘要: 模块 dispatch_center_repo.py，类型 repo；函数 11 个；使用表 __future__, datetime, latest_event, latest_loc, latest_photo, locations, order_execution_events, order_execution_photos, orders, typing, user_data_scopes, users, vehicle_locations。
- 风险: 可能涉及订单编号与主键口径；涉及全局地点能力

## MOD-0100 | drivers_repo
- 类型: repo
- 路径: `repo/drivers_repo.py`
- 摘要: 模块 drivers_repo.py，类型 repo；函数 7 个；使用表 __future__, drivers, typing。
- 风险: 无

## MOD-0101 | driver_binding_repo
- 类型: repo
- 路径: `repo/driver_binding_repo.py`
- 摘要: 模块 driver_binding_repo.py，类型 repo；函数 4 个；使用表 __future__, driver_user_bindings。
- 风险: 无

## MOD-0102 | driver_portal_repo
- 类型: repo
- 路径: `repo/driver_portal_repo.py`
- 摘要: 模块 driver_portal_repo.py，类型 repo；函数 15 个；使用表 __future__, datetime, drivers, order_execution_events, orders, repo, typing。
- 风险: 可能涉及订单编号与主键口径

## MOD-0103 | driver_portal_repo_fix
- 类型: repo
- 路径: `repo/driver_portal_repo_fix.py`
- 摘要: 模块 driver_portal_repo_fix.py，类型 repo；函数 13 个；使用表 __future__, datetime, dispatch_assignments, driver_user_bindings, drivers, order_execution_events, orders, repo, typing。
- 风险: 可能涉及订单编号与主键口径；涉及派车主链路

## MOD-0104 | execution_repo
- 类型: repo
- 路径: `repo/execution_repo.py`
- 摘要: 模块 execution_repo.py，类型 repo；函数 11 个；使用表 __future__, datetime, order_execution_events, order_execution_photos, orders, repo, sqlite_master。
- 风险: 无

## MOD-0105 | locations_repo
- 类型: repo
- 路径: `repo/locations_repo.py`
- 摘要: 模块 locations_repo.py，类型 repo；函数 20 个；使用表 __future__, datetime, drivers, locations, repo, typing, vehicles。
- 风险: 涉及全局地点能力

## MOD-0106 | orders_repo
- 类型: repo
- 路径: `repo/orders_repo.py`
- 摘要: 模块 orders_repo.py，类型 repo；函数 34 个；使用表 companies, company_daily_sequences, datetime, order_execution_events, order_pool, orders, quick_orders。
- 风险: 可能涉及订单编号与主键口径

## MOD-0107 | order_attachments_repo
- 类型: repo
- 路径: `repo/order_attachments_repo.py`
- 摘要: 模块 order_attachments_repo.py，类型 repo；函数 26 个；使用表 __future__, datetime, order_attachments, pathlib, route_template_files, typing。
- 风险: 无

## MOD-0108 | order_execution_repo
- 类型: repo
- 路径: `repo/order_execution_repo.py`
- 摘要: 模块 order_execution_repo.py，类型 repo；函数 6 个；使用表 __future__, datetime, order_execution_events, order_execution_photos, orders, repo, typing。
- 风险: 无

## MOD-0109 | order_parse_staging_repo
- 类型: repo
- 路径: `repo/order_parse_staging_repo.py`
- 摘要: 模块 order_parse_staging_repo.py，类型 repo；函数 6 个；使用表 __future__, order_parse_staging, typing。
- 风险: 无

## MOD-0110 | order_pool_repo
- 类型: repo
- 路径: `repo/order_pool_repo.py`
- 摘要: 模块 order_pool_repo.py，类型 repo；函数 15 个；使用表 __future__, datetime, order_execution_events, order_pool, orders, typing。
- 风险: 无

## MOD-0111 | order_v2_import_repo
- 类型: repo
- 路径: `repo/order_v2_import_repo.py`
- 摘要: 模块 order_v2_import_repo.py，类型 repo；函数 8 个；使用表 __future__, order_parse_staging, orders, typing。
- 风险: 无

## MOD-0112 | portal_import_service
- 类型: repo
- 路径: `repo/portal_import_service.py`
- 摘要: 模块 portal_import_service.py，类型 repo；函数 3 个；使用表 __future__, drivers, locations, repo, typing, vehicles。
- 风险: 涉及全局地点能力

## MOD-0113 | publish_jobs_repo
- 类型: repo
- 路径: `repo/publish_jobs_repo.py`
- 摘要: 模块 publish_jobs_repo.py，类型 repo；函数 6 个；使用表 无明显表引用。
- 风险: 无

## MOD-0114 | role_repo
- 类型: repo
- 路径: `repo/role_repo.py`
- 摘要: 模块 role_repo.py，类型 repo；函数 4 个；使用表 __future__, datetime, user_company_roles。
- 风险: 无

## MOD-0115 | route_templates_repo
- 类型: repo
- 路径: `repo/route_templates_repo.py`
- 摘要: 模块 route_templates_repo.py，类型 repo；函数 18 个；使用表 __future__, datetime, orders, route_templates, typing。
- 风险: 无

## MOD-0116 | settlement_repo
- 类型: repo
- 路径: `repo/settlement_repo.py`
- 摘要: 模块 settlement_repo.py，类型 repo；函数 13 个；使用表 __future__, carrier_settlements, datetime, order_pool, orders, pathlib, typing。
- 风险: 无

## MOD-0117 | status_dict
- 类型: repo
- 路径: `repo/status_dict.py`
- 摘要: 模块 status_dict.py，类型 repo；函数 2 个；使用表 __future__, typing。
- 风险: 无

## MOD-0118 | vehicles_repo
- 类型: repo
- 路径: `repo/vehicles_repo.py`
- 摘要: 模块 vehicles_repo.py，类型 repo；函数 6 个；使用表 __future__, typing, vehicles。
- 风险: 无

## MOD-0119 | vehicle_location_repo
- 类型: repo
- 路径: `repo/vehicle_location_repo.py`
- 摘要: 模块 vehicle_location_repo.py，类型 repo；函数 4 个；使用表 __future__, datetime, latest, locations, typing, vehicle_locations。
- 风险: 涉及全局地点能力

## MOD-0120 | create_user
- 类型: python
- 路径: `tools/create_user.py`
- 摘要: 模块 create_user.py，类型 python；函数 2 个；使用表 datetime, pathlib。
- 风险: 无
