# PATTERN-DOC-001 SQL + MD 双写沉淀法

## 基本信息
- pattern_code: PATTERN-DOC-001
- pattern_level: standard
- category_l1: task_engine
- category_l2: dual_write_journal
- project_scope: general

## 问题模式
开发动作只存数据库或只写文档，后续难检索或难阅读。

## 根因
结构化记录与人类可读记录脱节。

## 标准修法
1. SQL 记录 event；
2. 写 changelog/daily 或 milestones md；
3. 保持事件摘要一致；
4. 支持按任务或时间追溯。

## 方案摘要
关键事件同时写 SQL 与 md，形成结构化索引 + 可读说明。

## 适用范围
任务日志、测试记录、快照记录、方法沉淀。

## 不适用情况
纯临时调试且无需留痕时。

## 相关文件
scripts/doc_journal_service.py

## 相关表
doc_sync_records

## 标签
docs,sql,journal,changelog

## 验证规则
SQL 与 md 均可追溯到同一事件。
