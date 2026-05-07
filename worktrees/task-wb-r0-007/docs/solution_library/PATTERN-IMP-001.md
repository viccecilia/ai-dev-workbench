# PATTERN-IMP-001 Markdown 任务导入标准法

## 基本信息
- pattern_code: PATTERN-IMP-001
- pattern_level: standard
- category_l1: import_export
- category_l2: markdown_task_import
- project_scope: workbench_only

## 问题模式
任务清单导入时字段丢失、标题不匹配、覆盖更新错位。

## 根因
Markdown 结构不统一，解析规则不清晰，SQL 更新参数顺序不稳定。

## 标准修法
1. 统一 ### TASK-XXX 标题格式；
2. 解析状态/模块/优先级；
3. 解析目标/涉及表/页面/测试/完成定义；
4. 插入或覆盖更新。

## 方案摘要
统一任务 markdown 模板，解析标题、字段和区块，再写入 dev_tasks。

## 适用范围
Workbench 任务导入。

## 不适用情况
非结构化随笔文档。

## 相关文件
scripts/task_import_service.py

## 相关表
dev_tasks

## 标签
markdown,task,import

## 验证规则
导入后任务数量正确；字段映射完整；覆盖更新不报错。
