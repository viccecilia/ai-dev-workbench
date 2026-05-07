# Plus Sync 使用说明

## 目的
把 ChatGPT Plus 针对大项目、大节点生成的底稿结果回传到本地 Workbench。

## 流程
1. Workbench 生成需要 Plus 分析的提醒
2. 你把项目和蓝图上传到 ChatGPT Plus
3. ChatGPT Plus 返回 SQL / MD 文件
4. 你把回传文件放进 `plus_sync/inbox/<批次名>/`
5. 本地执行同步
6. SQL 导入数据库，MD 复制到 `docs/project_map/`
