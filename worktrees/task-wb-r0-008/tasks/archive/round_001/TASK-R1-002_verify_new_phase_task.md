### TASK-R1-002 验证执行器是否真正切换到新任务

**Priority:** P1  
**Related Files:** scripts/phase_executor.py, scripts/run_phase_executor.py  
**Related Tables:** phase_goal_tasks, phase_goals  
**Tests to Run:** python scripts/run_phase_executor.py --phase-code ROUND-001  
**Done Definition:** 输出结果中 current_task_code=TASK-R1-002 或至少能正确读取 ROUND-001 下任务，不再执行 TASK-P0-001。

#### 目标
确保 Workbench 不再执行旧任务 TASK-P0-001，而是执行 ROUND-001 下的任务。

#### 背景
当前虽然 ROUND-001 已经能被执行，但任务文件导入后 related_files 为空，导致执行器无法继续。