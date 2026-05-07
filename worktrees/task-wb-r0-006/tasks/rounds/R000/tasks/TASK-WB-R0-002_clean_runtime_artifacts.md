### TASK-WB-R0-002 清理运行态垃圾与 pycache 机制

**Priority:** P0
**Status:** pending
**Agent Type:** backend
**Related Files:** scripts/init_workbench.py, scripts/create_self_dev_tables.py, scripts/workbench_db.py, runtime/, scripts/__pycache__, ui/__pycache__
**Tests to Run:** python -m py_compile scripts/init_workbench.py
python -m py_compile scripts/create_self_dev_tables.py
**Done Definition:** 项目提供可重复执行的清理机制；默认压缩包和版本库不再携带 pycache、旧日志、旧测试报告。

## 任务目的
当前 slim 包中仍残留 `__pycache__` 和运行态产物，母机不够干净。

## 具体要求
1. 增加或补强清理脚本，例如：`scripts/clean_runtime.py`。
2. 清理对象至少包括：
   - `scripts/__pycache__`
   - `ui/__pycache__`
   - `runtime/logs/*`
   - `runtime/reports/*`
   - 非必要测试输出
3. 保留 `.gitkeep` 和数据库初始化所需最小结构。
4. `init_workbench.py` 需明确区分：初始化 vs 清理，不要误删业务配置。

## 验收点
- 清理脚本可重复执行。
- 清理后 Workbench 仍能正常启动。
- 运行态文件路径规则清楚。
