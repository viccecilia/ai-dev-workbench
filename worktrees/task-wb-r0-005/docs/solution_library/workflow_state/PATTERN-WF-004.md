# PATTERN-WF-004 执行事件统一写 order_execution_events

## 基本信息
- pattern_code: PATTERN-WF-004
- pattern_level: standard
- category_l1: workflow_state
- category_l2: event_sync
- project_scope: dada_only

## 问题模式
司机执行过程无法形成统一时间线。

## 根因
发布、接单、派车、执行等动作没有统一写事件表。

## 标准修法
1. 统一事件类型字典；
2. 所有动作统一写事件；
3. orders 仅同步当前状态摘要。

## 方案摘要
所有关键动作统一写 order_execution_events，主表只保存聚合事实。

## 适用范围
发布、接单、派车、司机上报、异常、财务推进。

## 不适用情况
无。

## 相关文件
无

## 相关表
order_execution_events,orders

## 标签
dada,event,timeline

## 验证规则
时间线节点完整；动作与事件一致。
