# PATTERN-WF-002 司机取单必须 binding + assignment 驱动

## 基本信息
- pattern_code: PATTERN-WF-002
- pattern_level: standard
- category_l1: workflow_state
- category_l2: driver_binding
- project_scope: dada_only

## 问题模式
司机端当前任务不稳定，依赖 driver_name 或用户名模糊匹配。

## 根因
司机账号与司机实体未通过 binding 稳定映射。

## 标准修法
1. username -> driver_user_bindings；
2. 取 driver_id；
3. 查询 dispatch_assignments；
4. 聚合 orders。

## 方案摘要
司机取单统一通过 binding 与 assignment 链路定位。

## 适用范围
司机当前任务、即将任务、司机日历。

## 不适用情况
无司机账号体系时。

## 相关文件
portal_driver/main.py

## 相关表
driver_user_bindings,dispatch_assignments,orders

## 标签
dada,driver,binding

## 验证规则
司机端不再直接从 orders 模糊取单；多司机场景结果稳定。
