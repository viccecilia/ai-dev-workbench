# Round-003 使用说明

把这些文件放进你的 Workbench：

```text
AI_dev_workbench/
└─ tasks/
   └─ round_003/
      ├─ ROUND-003_GOAL.md
      ├─ TASK-R3-001_add_carrier_calendar_entry.md
      ├─ TASK-R3-002_create_carrier_calendar_page.md
      ├─ TASK-R3-003_load_real_orders_into_carrier_calendar.md
      └─ TASK-R3-004_map_statuses_in_carrier_calendar.md
```

## 推荐执行顺序
1. TASK-R3-001
2. TASK-R3-002
3. TASK-R3-003
4. TASK-R3-004

## 本轮核心目标
不是做司机端，也不是做复杂排班，而是：

```text
车公司端可见订单
→ 任务日历页面
→ 日历显示真实订单
```

## 本轮通过标准
理想结果：

```text
carrier_calendar_page_exists = ok
carrier_calendar_route_exists = ok
carrier_calendar_loads_real_orders = ok
carrier_calendar_shows_transfer_and_charter = ok
```

## 本轮通过后
下一轮进入：
- 车公司接单后生成任务 / 派单记录
- 再往后是司机端任务接收与状态回传
