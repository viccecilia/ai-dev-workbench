
# TASK-R007-005A-PHASE-AWARENESS-PATCH

Round: TASK-R007

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-04-29T14:26:54

Prompt Summary:
TASK-R007-005A-PHASE-AWARENESS-PATCH

目标：
修复 Self-Improvement Layer 输出中 phase/round 错误显示为 R006 的问题。

允许修改：
- scripts/self_improvement_analyzer.py
- runtime/self_improvement/result.json
- runtime/self_improvement/SYSTEM_EVOLUTION_REPORT.md
- patch_summary.md

禁止修改：
- queue core
- validator core
- context brain
- governance core
- product code
- UI
- database schema

必须实现：
1. phase / round 不允许硬编码为 R006
2. 优先读取当前 runtime / blueprint / goal_state 中的真实阶段
3. 当前应识别为 R007
4. 重新生成 self_improvement 输出
5. result.json 中应显示：
   "phase": "R007"
   或
   "round": "R007"

验收标准：
- 不再出现 R006 Governance Layer
- 不重写 self improvement analyzer
- 不修改核心系统
- 只修 phase awareness

输出：
- result.json
- patch_summary.md
