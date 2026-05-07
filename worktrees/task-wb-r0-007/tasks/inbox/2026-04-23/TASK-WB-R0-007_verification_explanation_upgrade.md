### TASK-WB-R0-007 Verification 说明增强

**Priority:** P1
**Status:** pending
**Agent Type:** backend
**Related Files:** scripts/verification_service.py, ui/dev_console.py, scripts/dashboard_state_service.py
**Tests to Run:** python -m py_compile scripts/verification_service.py
**Done Definition:** 验证结果不仅有 passed/partial/failed，还要有可读 summary、checks 详情与失败原因说明。

## 任务目的
Workbench 后续是母机验收层，必须“会说明为什么过/为什么不过”。

## 具体要求
1. `verify_task()` 返回结果中保留：
   - summary
   - checks_total
   - checks_passed
   - checks 明细
2. summary 文字要可直接展示给人看。
3. UI 可查看最近一次 verification 结果摘要。
4. 失败时保留 stderr/stdout 尾部，便于定位。

## 验收点
- 每个 task 的验收结果都有可解释说明。
- Dashboard 或日志页能看到最近失败原因。
