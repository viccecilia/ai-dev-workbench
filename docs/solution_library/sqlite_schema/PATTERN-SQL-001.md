# PATTERN-SQL-001 SQLite 文件路径与文件校验标准法

## 基本信息
- pattern_code: PATTERN-SQL-001
- pattern_level: standard
- category_l1: sqlite_schema
- category_l2: file_path_guard
- project_scope: general

## 问题模式
导入 markdown 或读取 sqlite 时，传入目录路径、容器路径或错误文件路径导致报错。

## 根因
路径来源混乱，未在读取前区分文件与目录，也未做 exists/is_dir 校验。

## 标准修法
1. 使用 Path(path).expanduser()；
2. 判断 exists()；
3. 判断 is_dir()；
4. 对目录和文件分别处理；
5. 给出明确本机路径提示。

## 方案摘要
所有文件读取操作前统一做 Path 校验，并返回明确错误信息。

## 适用范围
任务导入、日志读取、快照、文档生成。

## 不适用情况
无。

## 相关文件
scripts/task_import_service.py

## 相关表
无

## 标签
sqlite,path,import,file

## 验证规则
错误路径时给出可读报错；目录与文件不混淆。
