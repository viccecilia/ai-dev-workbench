# CODEX CONTEXT

Generated At: 2026-04-26 19:10:20

## Current Task
- task_code: TASK-WB-R0-008
- title: R0 验收与归档脚本
- description: python -m py_compile scripts/flow_report_service.py

## 任务目的
母机要学会“完成一轮后留下可复盘的痕迹”。

## 具体要求
1. 为 R0 增加 round report 输出约定，至少包括：
   - 完成任务数
   - failed / partial 列表
   - blocker 摘要
   - 建议下一轮
2. 在 `tasks/rounds/R000/reports/` 下写入报告。
3. 让 `run_task_folder_pipeline.py` 或相关脚本能跑通一次 round 收尾流程。
4. 产物可直接上传给 Plus 做阶段验收。

## 验收点
- R0 跑完后有完整 round 报告。
- 可作为 R1 拆解依据。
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
