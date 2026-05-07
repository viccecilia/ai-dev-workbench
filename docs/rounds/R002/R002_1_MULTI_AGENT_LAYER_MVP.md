# R002-1 Multi-Agent Layer MVP

日期：2026-04-27

---

# 目标

在现有 Workbench 上新增最小多代理层：

```text
task
→ Planner Agent
→ Executor Agent
→ Reviewer Agent
→ Codex
→ Verification
→ Lessons / Archive
```

本轮不做完整 multi-agent swarm。

只做三代理 MVP：

* Planner Agent
* Executor Agent
* Reviewer Agent

---

# 为什么做这一轮

R001 已经完成：

```text
task
→ skill match
→ CODEX_CONTEXT injection
→ Codex execution
→ capability review
```

但当前系统仍然偏单线程：

```text
一个 task
→ 一次执行
→ 一次验证
```

R002-1 的目标是让系统开始具备：

```text
拆解任务
准备执行上下文
独立复核
决定是否进入 Codex
```

---

# 新增文件

```text
scripts/multi_agent_orchestrator_service.py
docs/rounds/R002/R002_1_MULTI_AGENT_LAYER_MVP.md
memory/agents/AGENT_SYSTEM_MAP.md
```

运行后生成：

```text
runtime/multi_agent/<TASK_ID>/
├── execution_plan.json
├── execution_result.json
├── review_report.json
├── multi_agent_summary.json
└── CODEX_MULTI_AGENT_CONTEXT.md

memory/agents/
└── agent_registry.json
```

---

# 三代理职责

## 1. Planner Agent

职责：

* 读取 task
* 判断风险
* 拆解执行步骤
* 生成 acceptance criteria

输出：

```text
execution_plan.json
```

---

## 2. Executor Agent

职责：

* 不直接替代 Codex
* 根据 plan 生成 Codex 可读上下文
* 准备执行包

输出：

```text
execution_result.json
CODEX_MULTI_AGENT_CONTEXT.md
```

---

## 3. Reviewer Agent

职责：

* 检查 plan 是否完整
* 检查 executor 是否产出必要文件
* 判断是否可以进入 Codex

输出：

```text
review_report.json
```

推荐结果：

```text
pass_to_codex
retry_planning
```

---

# 使用方式

```powershell
python -m scripts.multi_agent_orchestrator_service --task TASK-R002-001-DEMO
```

或者直接传任务文本：

```powershell
python -m scripts.multi_agent_orchestrator_service --task TASK-R002-001-DEMO --task-text "Fix Python service import error"
```

---

# 验收标准

通过标准：

* 能生成 execution_plan.json
* 能生成 execution_result.json
* 能生成 review_report.json
* 能生成 CODEX_MULTI_AGENT_CONTEXT.md
* Reviewer 能给出 pass_to_codex 或 retry_planning
* memory/agents/agent_registry.json 能记录 agent run

---

# R002-1 不做什么

本轮不做：

* 自动修改项目代码
* 自动多轮 retry
* 多代理并发
* Planner/Reviewer 使用大模型自治
* 替换 Codex
* 替换 Verification

---

# 本轮定位

```text
R002-1 = Multi-Agent Skeleton
```

它是未来 R002-2 / R002-3 的基础。

下一轮可以继续做：

```text
R002-2 Agent Retry Loop
R002-3 Agent Decision Log
R002-4 Planner + Skill Selector 合并
```
