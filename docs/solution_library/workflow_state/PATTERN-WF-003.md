# PATTERN-WF-003 订单状态统一读取 orders.current_status

## 基本信息
- pattern_code: PATTERN-WF-003
- pattern_level: standard
- category_l1: workflow_state
- category_l2: status_sync
- project_scope: dada_only

## 问题模式
不同页面显示的订单状态不一致。

## 根因
各页面各自读取 booking_status / execution_status / pool_status 等零散字段。

## 标准修法
1. 统一状态字典；
2. 所有主视图读取 current_status；
3. 事件时间线单独读取 order_execution_events。

## 方案摘要
列表与详情页统一读取 orders.current_status 作为当前事实。

## 适用范围
旅行社台账、详情、车公司列表、平台监控。

## 不适用情况
历史审计明细查看时。

## 相关文件
无

## 相关表
orders

## 标签
dada,status,current_status

## 验证规则
各端列表状态一致；详情摘要一致。
