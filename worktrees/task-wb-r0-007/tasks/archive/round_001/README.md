# Round-001 使用说明

把这些文件放进你的 Workbench，例如：

```text
AI_dev_workbench/
└─ tasks/
   └─ round_001/
      ├─ ROUND-001_GOAL.md
      ├─ TASK-R1-001_fix_phase_switch.md
      └─ TASK-R1-002_verify_new_phase_task.md
```

## 推荐执行方式
你可以先让 Plus 读 `ROUND-001_GOAL.md`，确认本轮目标；

然后把两个任务单拆给 Workbench 执行。

## 本轮优先级
先做：

1. TASK-R1-001
2. TASK-R1-002

## 本轮通过标准
最终输出应出现：

```text
phase_code = PHASE-P0-PUBLISH
current_task_code = TASK-P0-PUB-002
```

## 本轮通过后
下一轮进入：
- publish_to_pool 主链路修复
- 车公司端任务日历开发
