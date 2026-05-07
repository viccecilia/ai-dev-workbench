# PATTERN-WF-005 完成后自动进入待结算

## 基本信息
- pattern_code: PATTERN-WF-005
- pattern_level: standard
- category_l1: workflow_state
- category_l2: settlement_trigger
- project_scope: dada_only

## 问题模式
订单完成后没有稳定进入待结算。

## 根因
completed 动作后未同步 settlement_status。

## 标准修法
1. 写 completed 事件；
2. 同步 execution_status/current_status；
3. 同步 settlement_status = pending。

## 方案摘要
订单完成事件后，自动将 settlement_status 置为 pending。

## 适用范围
司机完成动作、车公司结算页、旅行社财务摘要。

## 不适用情况
异常中止订单。

## 相关文件
无

## 相关表
orders,order_execution_events

## 标签
dada,settlement,completed

## 验证规则
完成后待结算列表可见；财务摘要正确。
