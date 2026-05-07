# ROUND-CODEX-20260506220129

Goal ID: `GOAL-UI-20260506220129`

Goal Name: 新增 scripts/execution_score.py

Execution Mode: `codex`

User task:

```text
新增 scripts/execution_score.py
实现函数：
evaluate_execution_result(result: dict) -> dict
规则：
1. result.status == "accepted"
   → success = true
   → recoverable = false
   → next_allowed_action = "start_next_ready_round"
2. result.status == "failed" 且 error_type in ["missing_file", "content_mismatch", "summary_quality_failed"]
   → success = false
   → recoverable = true
   → next_allowed_action = "retry_current_round"
3. result.status == "failed" 且 error_type == "scope_drift"
   → success = false
   → recoverable = false
   → next_allowed_action = "stop_due_to_scope_drift"
4. result.status == "blocked"
   → success = false
   → recoverable = false
   → next_allowed_action = "request_human_decision"
5. 未知 status
   → success = false
   → recoverable = false
   → next_allowed_action = "request_human_decision"
测试任务:
新增 tests/test_execution_score.py
至少覆盖：
✔ accepted → start_next_ready_round
✔ failed + missing_file → retry_current_round
✔ failed + summary_quality_failed → retry_current_round
✔ failed + scope_drift → stop_due_to_scope_drift
✔ blocked → request_human_decision
✔ unknown status → request_human_decision
协作验收任务:
确认 Codex 能完成：
- 新增逻辑模块
- 新增测试
- 跑通测试
- 输出 ROUND_SUMMARY.md
- 输出 TASK_RESULTS/{TASK_ID}_RESULT.md
- Workbench Gate accepted
允许修改:
scripts/execution_score.py
tests/test_execution_score.py
禁止修改:
scripts/round_queue_runner.py
scripts/round_queue_guard.py
scripts/codex_verification_generator.py
scripts/codex_result_intake.py
runtime/kernel/
数据库
业务代码
ui/
必须运行的验证:
python -B -m unittest tests.test_execution_score -v
完成定义:
✔ scripts/execution_score.py 存在
✔ evaluate_execution_result() 规则正确
✔ tests/test_execution_score.py 存在
✔ 6 个测试全部通过
✔ Codex 输出完整 evidence bundle
✔ Workbench Gate accepted
输出格式:
- 修改了什么
- 每个任务状态
- 验证结果
- 协作验收结果
- 未完成/风险
- 下一轮建议
```

Expected output requested by user/goal:

```text
runtime/test_creation/ui_task_20260506220129.txt
```
