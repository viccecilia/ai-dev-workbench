# CURRENT_GAPS

## 1. 订单主链路双轨并存

当前真实项目同时存在：

- `orders / order_pool / dispatch_assignments / order_execution_events`
- `order_parse_staging / orders_main / orders_transfer_ext / orders_charter_ext`

这不是纯文档层面的设想，而是代码和数据库里都真实存在。

影响：

- 发布页和大厅页还大量围绕 `orders / order_pool`
- v2 结构化订单链已落地，但尚未成为全站唯一订单源
- 后续任何“新增字段”“状态推进”“查询口径”都可能需要双写或双修

## 2. 平台地点审核闭环未落地完全

`portal_platform/location_review_page.py` 已存在，但它是通过探测 `locations` 表里是否存在 `review_status` / `is_unknown` 字段来决定显示内容。  
而当前 `locations` 实表仅确认有：

- `std_name`
- `loc_type`
- `aliases`

说明地点审核 UI 已有，但审核字段、审核动作、审核流程表述还没有完全收口到数据库层。

## 3. dispatch_assignments 已存在，但旧版/修正版 repo 并存

真实存在：

- `repo/dispatch_assignment_repo.py`
- `repo/dispatch_assignment_repo_fix.py`

以及：

- `repo/driver_portal_repo.py`
- `repo/driver_portal_repo_fix.py`

这说明“接单 -> 分配 -> 司机执行”链已经在修正中，但还没有完全完成旧版退场。

## 4. publish_page 仍带大量开发态桥接和兜底逻辑

从 `portal_agency/publish_orders_bridge.py` 可见其自我说明即为“开发态联动桥”。  
这意味着当前发布动作虽然可跑，但依然偏“兼容写库”，还不是最终稳定收敛版。

## 5. 平台、车公司、旅行社端已成型，但局部仍有 placeholder / mock / fallback 痕迹

已识别到的真实现象包括：

- `portal_agency/main.py` 里仍有 map placeholder
- `portal_carrier/carrier_portal_streamlit_skeleton.py` 仍保留 mock summary / mock orders / mock drivers / mock vehicles
- 多处页面存在 fallback、warning、placeholder 输入和兼容性兜底

## 6. 未发现 dev_console.db

本次压缩包中没有可直接读取的 `dev_console.db`。  
因此无法基于该库补充 Workbench 自身的任务状态、模块映射或执行日志。
