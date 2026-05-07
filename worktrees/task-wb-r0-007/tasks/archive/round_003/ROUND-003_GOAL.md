# ROUND-003 GOAL

## 本轮目标
为车公司端建立“任务日历页面”，并接入真实订单数据。

目标链路：

```text
车公司端可见订单
→ 车公司端任务日历页面
→ 日历中显示真实订单条
```

## 当前背景
Round-002 已经验证通过的部分：

- 旅行社端可新建订单
- 订单可发布到台账
- 日历有显示
- order_pool 有记录
- 车公司端可看到送迎单和包车单

这说明：
- 数据源已经存在
- 发布主链路已经打通
- 当前缺失的是车公司端的“任务日历页面”和对应数据映射

## 本轮不做
- 不做司机端页面
- 不做拖拽排班
- 不做复杂车辆冲突检测
- 不做完整 dispatch_assignments 深度联动
- 不做 UI 大重构

## 本轮成功标准
至少达到以下结果：

```text
carrier_calendar_page_exists = ok
carrier_calendar_route_exists = ok
carrier_calendar_loads_real_orders = ok
carrier_calendar_shows_transfer_and_charter = ok
```

## 本轮停止条件
满足以下任一条件即停止并交给 Plus 复核：

1. 页面已建立，且能显示真实订单
2. 页面已建立，但真实数据加载失败
3. 页面已建立，但状态映射失败
4. 数据源结构不统一，需要下一轮单独收敛

## 本轮之后的下一步
Round-003 完成后，再进入：

- Round-004：车公司接单后生成任务 / 派单记录
- Round-005：司机端任务接收与执行状态回传
