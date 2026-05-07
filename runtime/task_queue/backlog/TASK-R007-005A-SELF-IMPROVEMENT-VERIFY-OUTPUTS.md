
# TASK-R007-005A-SELF-IMPROVEMENT-VERIFY-OUTPUTS

Round: TASK-R007

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-04-29T14:14:23

Prompt Summary:
TASK-R007-005A-SELF-IMPROVEMENT-VERIFY-OUTPUTS

目标：
不要重写 self_improvement_analyzer.py，只验证并补齐 R007-005 输出闭环。

必须执行：
1. 运行 scripts/self_improvement_analyzer.py
2. 检查 runtime/self_improvement/ 是否真实生成全部文件
3. 生成 runtime/self_improvement/result.json
4. 生成 patch_summary.md
5. 明确区分真实 runtime 数据和测试样本数据

验收标准：
- 所有 required artifacts 存在
- result.json status = completed
- self_improvement_status = generated
- 不伪造历史数据
- 不修改核心系统
