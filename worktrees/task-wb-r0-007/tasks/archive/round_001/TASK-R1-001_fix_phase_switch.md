### TASK-R1-001 修复 run_phase_executor.py 的 phase 切换能力

**Priority:** P1  
**Related Files:** scripts/run_phase_executor.py, scripts/phase_executor.py  
**Related Tables:**  
**Tests to Run:** python scripts/run_phase_executor.py --phase-code ROUND-001  
**Done Definition:** 输出结果中 phase_code=ROUND-001，并且 current_task_code 不再回落到 TASK-P0-001。

#### 目标
让 scripts/run_phase_executor.py 真正读取命令行传入的 --phase-code，不再写死 PHASE-P0。

#### 背景
当前已确认：
- PHASE-P0-PUBLISH 已导入成功
- 但执行器之前仍输出 PHASE-P0

说明 run_phase_executor.py 或其下游调用链没有正确使用传入参数。