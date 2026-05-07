# Workbench v0.3 升级包

## 目的
先补 Workbench 的调度层和留痕层，不直接碰业务代码。

根据你当前真实运行结果：
- `tasks/round_001` 已成功导入 2 个任务
- 但执行 `python scripts/run_phase_executor.py --phase-code ROUND-001` 后，
  输出仍显示：
  - `phase_code = PHASE-P0`
  - `current_task_code = TASK-P0-001`

这说明：
- 任务导入已通
- 自动修复循环已通
- 但执行器 phase 切换未真正生效

---

## 升级内容
- `scripts/phase_switch_service.py`
- `scripts/set_active_phase.py`
- `scripts/executor_logger.py`
- `scripts/run_phase_executor.py`（升级版，建议覆盖）
- `docs/WORKBENCH_V03_README.md`

---

## 推荐放置位置
```text
AI_dev_workbench/
├─ docs/
│  └─ WORKBENCH_V03_README.md
└─ scripts/
   ├─ phase_switch_service.py
   ├─ set_active_phase.py
   ├─ executor_logger.py
   └─ run_phase_executor.py
```

---

## 建议执行顺序

### 1. 先切换 active phase
```bash
python scripts/set_active_phase.py ROUND-001
```

### 2. 再执行 Round-001
```bash
python scripts/run_phase_executor.py --phase-code ROUND-001
```

### 3. 检查输出
理想情况应接近：
```text
phase_code = ROUND-001
current_task_code = TASK-R1-001
```

---

## 自动生成的日志
每次执行 `run_phase_executor.py` 后，会自动生成：

```text
reports/executor_run_YYYYMMDD_HHMMSS.json
reports/executor_run_YYYYMMDD_HHMMSS.md
runtime/latest_executor_result.json
```

这样你可以把最新 md/json 直接发给新的 Plus 窗口。

---

## 注意
这版是增强层，不是假设你现有 Workbench 全部重构完成：

- 如果 `phase_executor.run_phase_executor_once` 已支持 `phase_code`，升级版会直接传入。
- 如果它还是旧接口，升级版会先尝试把 active phase 写入 runtime/db，再调用原执行器。

当前目标不是一步到位，而是先让：

```text
ROUND-001 真正可执行
```

通了之后，再推进：
- publish_to_pool 主链路
- 车公司端任务日历
