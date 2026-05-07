### TASK-WB-R0-006 Dashboard 状态机首页 V1

**Priority:** P1
**Status:** pending
**Agent Type:** ui
**Related Files:** ui/dev_console.py, scripts/dashboard_state_service.py, scripts/round_service.py, scripts/runtime_state_service.py
**Tests to Run:** python -m py_compile ui/dev_console.py
python -m py_compile scripts/dashboard_state_service.py
**Done Definition:** Dashboard 首页能展示总进度、活跃 Round、任务通过/部分通过/失败数、质量分、阻塞数、最近日志。

## 任务目的
现在 Dashboard 更像统计页，不是“状态机总控页”。

## 具体要求
1. 首页卡片至少展示：
   - rounds_total
   - tasks_total
   - quality_score
   - blockers
2. 明确显示：
   - active_round
   - active_round progress
   - 最近日志
   - 当前 runtime 状态
3. 给不同结果增加可读标签：通过 / 部分通过 / 失败。
4. 页面措辞统一为母机语义，而不是零散工具语义。

## 验收点
- 打开首页能一眼看出当前母机跑到哪里。
- 可以作为 Plus 阶段复盘的事实底座。
