
# TASK-R006-008B-PATH-NORMALIZATION

Round: R006 Strategic Validation

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-04-29T09:27:21

Prompt Summary:
只修路径统一。

当前错误：
scanner 引入了 artifacts/task_results/

这不是当前系统标准路径。

统一回：

inputs:
worktrees/

outputs:
runtime/feedback/
runtime/results/

要求：

1.
scan_codex_results.py 只能读取：

worktrees/task-xxx/

2.
只能输出：

runtime/feedback/
runtime/results/

3.
删除 artifacts/task_results 依赖

4.
不修改其他逻辑

5.
不进入 R007
