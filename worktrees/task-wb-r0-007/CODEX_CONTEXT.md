# CODEX CONTEXT

Generated At: 2026-04-26 19:09:43

## Current Task
- task_code: TASK-WB-R0-007
- title: Verification 说明增强
- description: ## 任务目的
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
