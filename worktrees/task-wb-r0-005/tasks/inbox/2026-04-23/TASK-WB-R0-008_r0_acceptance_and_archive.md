### TASK-WB-R0-008 R0 验收与归档脚本

**Priority:** P1
**Status:** pending
**Agent Type:** docs
**Related Files:** scripts/run_task_folder_pipeline.py, scripts/flow_report_service.py, docs/, tasks/rounds/R000/
**Tests to Run:** python -m py_compile scripts/run_task_folder_pipeline.py
python -m py_compile scripts/flow_report_service.py
**Done Definition:** R0 结束后可以自动生成 round 报告、验收摘要和归档说明，便于提交给 Plus 做阶段复盘。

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
