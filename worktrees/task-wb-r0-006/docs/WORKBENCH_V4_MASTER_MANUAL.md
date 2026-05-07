# AI Dev Workbench V4 总说明书

## 1. 定位
Workbench V4 是以状态机为核心的 AI 软件开发总控系统。

它承接：
- Plus 的规划能力
- Codex 的执行能力
- 本地验证的硬验收能力
- Dashboard 的可视化管理能力

形成闭环：
**蓝图驱动 → 任务拆解 → 多线程执行 → 自动验收 → 状态机推进 → 阶段纠偏**

## 2. 六层架构
### L0 战略层
- Blueprint Center
- Rule Center
- Book Center

### L1 规划层
- Round Planner
- Task Planner

### L2 执行层
- Codex Dispatch Center
- Worktree Manager

### L3 验证层
- Validation Center

### L4 状态机层
- Task / Round / Project State Machine

### L5 监控层
- Dashboard Center

### L6 纠偏层
- Plus Review Center

## 3. 推荐推进顺序
1. 数据层初始化
2. Round 管理
3. Task 队列
4. Codex 分发
5. 自动验收
6. Dashboard 总控
7. 阶段复盘
