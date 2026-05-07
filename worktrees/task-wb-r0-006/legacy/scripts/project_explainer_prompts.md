# ChatGPT Plus 回传标准

## 你上传到 ChatGPT Plus 的内容
- 项目压缩包
- docs/ 蓝图文档
- 可选：runtime/dev_console.db

## 请 ChatGPT Plus 回传以下文件

### SQL
- `project_modules.sql`
- `project_tables.sql`
- `project_flows.sql`
- `shared_components.sql`

要求：
- 使用 `INSERT OR REPLACE INTO ...` 或 `DELETE + INSERT` 方式
- 表结构必须对应本地 Workbench 的表

### MD
- `PROJECT_OVERVIEW.md`
- `MODULE_INDEX.md`
- `TABLE_INDEX.md`
- `FLOW_INDEX.md`
- `SHARED_COMPONENTS.md`
- `CURRENT_GAPS.md`
- `NEXT_RECOMMENDATION.md`

## 本地落盘方式
请把这批文件放进：

`plus_sync/inbox/<批次名>/`

例如：

`plus_sync/inbox/2026-04-14_project_explainer_v1/`

然后在 Workbench 中点击“同步 Plus 回传结果”。
