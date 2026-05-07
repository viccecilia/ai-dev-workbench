# PROJECT_OVERVIEW

## 项目识别结果

本底稿基于压缩包内真实项目生成，核心根目录为 `planfome/`，主应用入口为 `app.py`，主数据库为 `dispatch.sqlite3`。

已确认存在的核心目录：

- `repo/`
- `core/`
- `dispatch_calendar/`
- `dispatch_center/`
- `portal_agency/`
- `portal_carrier/`
- `portal_driver/`
- `portal_platform/`
- `ui/`
- `docs/`
- `AI_dev_workbench/`

## 当前项目性质

这是一个面向日本送迎/包车场景的多端派车系统，已具备以下真实模块：

- 旅行社端
- 车公司端
- 司机端
- 平台端
- 日历调度
- 订单大厅 / 市场池
- 线路模板
- 地点库
- 执行事件 / 照片 / 车辆位置

## 当前最重要的结构判断

压缩包内已经存在 **两套订单主链路并行**：

### A. 旧主链 / 运行链
- `orders`
- `order_pool`
- `dispatch_assignments`
- `order_execution_events`
- `vehicle_locations`

这一套已经被日历、大厅、车公司端、司机端等实际页面直接读取和推进。

### B. 新结构化链
- `order_parse_staging`
- `orders_main`
- `orders_transfer_ext`
- `orders_charter_ext`

这一套已经有真实 repo 与导入逻辑，但还没有完全替代 A 链。

## 文档与蓝图

项目内真实存在以下蓝图/说明文档：

- `docs/01_PROJECT_MASTER_DOC.md`
- `docs/02_ARCHITECTURE.md`
- `docs/03_DATABASE.md`
- `docs/04_CODE_STRUCTURE.md`
- `docs/06_AGENCY_PORTAL_FLOW.md`
- `docs/07_PLATFORM_FRAMEWORK.md`
- `AI_dev_workbench/README.md`
- `AI_dev_workbench/docs/05_DADA_UI_MASTER_SPEC.md`

## 数据库识别结果

已从 `dispatch.sqlite3` 识别到 **33 张真实表**。  
其中当前有数据的关键表包括：

- `order_pool`（47）
- `orders`（23）
- `order_parse_staging`（64）
- `orders_main`（22）
- `drivers`（44）
- `vehicles`（34）
- `locations`（27）

## dev_console.db 检查

本次上传内容中 **未发现 `dev_console.db` 或同名工作台数据库文件**。  
因此本底稿的数据库事实来源仅基于：

- `dispatch.sqlite3`
- 代码中的 repo / init_db / page 逻辑
- 项目内 Markdown 蓝图文档
