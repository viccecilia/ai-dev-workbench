# PATTERN-TST-001 任务完成度检测标准法

## 基本信息
- pattern_code: PATTERN-TST-001
- pattern_level: standard
- category_l1: test_validation
- category_l2: task_completion_check
- project_scope: workbench_only

## 问题模式
任务标记完成，但实际上文件、表、测试或验收条件未满足。

## 根因
仅靠人工主观判断完成，没有结构化验收。

## 标准修法
1. 检查 related_files 是否存在；
2. 检查 related_tables 是否出现在代码或 schema 中；
3. 检查最近测试结果；
4. 对照 done_definition；
5. 计算完成度。

## 方案摘要
从文件、表、测试、验收四个维度综合判定任务完成度。

## 适用范围
Workbench 任务中心、Dashboard。

## 不适用情况
无任务定义时。

## 相关文件
scripts/task_check_service.py

## 相关表
dev_tasks,test_runs,repo_scan_runs,daily_dev_logs

## 标签
validation,task,completion

## 验证规则
完成度分数可解释；各维度来源明确。
