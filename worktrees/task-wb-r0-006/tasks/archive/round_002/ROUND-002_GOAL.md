# ROUND-002 GOAL

## 本轮目标
打通 Planfome 的发布主链路：

```text
旅行社发布
→ orders
→ order_pool
→ 车公司 marketplace 可见
```

## 当前背景
Round-001 已经基本打通了 Workbench 的基础执行闭环：

- 任务文件可导入
- phase 可切换
- 执行器可读取当前轮任务
- auto_fix_loop 可执行
- 执行日志可生成

因此本轮开始，正式把重心转回 planfome 业务主链路。

## 当前已知断点
根据前面的检测结果，主问题集中在以下几类：

1. 发布动作不稳定，建单入口需进一步稳固
2. `orders -> order_pool` 未完全打通
3. marketplace 状态过滤与发布状态不一致
4. 测试链路需要更清晰地给出失败层级

## 本轮成功标准
至少达到以下结果：

```text
create_order = ok
orders_exists = ok
order_pool_exists = ok
marketplace_visible = ok
```

## 本轮停止条件
满足以下任一条件即停止并交给 Plus 复核：

1. 主链路全部通过
2. 建单成功，但 order_pool 仍失败
3. marketplace 仍不可见
4. 出现新的数据库结构或状态字段不一致问题

## 本轮之后的下一步
Round-002 通过后，再进入：

- Round-003：车公司端任务日历真实数据接入
- Round-004：派车动作与 dispatch_assignments 联动
