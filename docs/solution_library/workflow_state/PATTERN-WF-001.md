# PATTERN-WF-001 派车动作必须一落表

## 基本信息
- pattern_code: PATTERN-WF-001
- pattern_level: standard
- category_l1: workflow_state
- category_l2: assignment_flow
- project_scope: dada_only

## 问题模式
点击派车后，司机端没有任务，车公司日历也不显示。

## 根因
调度动作只更新 orders，没有写 dispatch_assignments。

## 标准修法
1. 写 dispatch_assignments；
2. 同步 orders.assigned_driver_id / assigned_vehicle_id / current_status；
3. 写 assign 事件；
4. 刷新司机端与日历链路。

## 方案摘要
正式派车必须写 dispatch_assignments，并同步主表与事件表。

## 适用范围
调度中心、司机任务、车公司日历、平台监控。

## 不适用情况
仅草稿预分配时。

## 相关文件
portal_carrier/dispatch_page.py

## 相关表
dispatch_assignments,orders,order_execution_events

## 标签
dada,dispatch,assignment

## 验证规则
派车后司机端出现任务；日历显示派车结果；时间线有 assign。
