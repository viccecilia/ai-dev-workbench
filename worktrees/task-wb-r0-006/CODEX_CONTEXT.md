# CODEX CONTEXT

Generated At: 2026-04-26 19:05:23

## Current Task
- task_code: TASK-WB-R0-006
- title: Dashboard 状态机首页 V1
- description: python -m py_compile scripts/dashboard_state_service.py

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
- round_code: R000

## Relevant Lessons
- LESSON-0001 | Python service 必须使用 module 模式运行 | 统一使用 python -m scripts.xxx 的方式运行 Workbench service。

## Blueprint Summary
```json
{
  "message": "task_registry.json not found"
}
```

## Execution Rules
- Avoid duplicate imports
- Run verification after code changes
- Write result.json after task completion
- Use python -m scripts.xxx for services
