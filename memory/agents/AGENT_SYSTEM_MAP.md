# Agent System Map

日期：2026-04-27

---

# 当前 Agent 层定位

Workbench 当前进入：

```text
Multi-Agent Layer MVP
```

不是完整 autonomous swarm。

当前目标是建立：

```text
任务拆解
执行准备
独立复核
```

---

# Agent 分层

## 树干 Agent

### Planner Agent

能力类型：

```text
planning
```

职责：

* 读取任务
* 拆解步骤
* 判断风险
* 生成 acceptance criteria

---

### Executor Agent

能力类型：

```text
execution
```

职责：

* 根据 plan 准备执行上下文
* 生成 Codex 可读文档
* 不直接替代 Codex

---

### Reviewer Agent

能力类型：

```text
review
verification
```

职责：

* 检查 planner 输出
* 检查 executor 输出
* 决定是否进入 Codex

---

# 当前运行链路

```text
task
↓
multi_agent_orchestrator_service.py
↓
Planner Agent
↓
execution_plan.json
↓
Executor Agent
↓
CODEX_MULTI_AGENT_CONTEXT.md
↓
Reviewer Agent
↓
review_report.json
↓
Codex
↓
Verification
```

---

# 当前边界

Agent 当前只负责：

```text
planning / context / review
```

Codex 仍负责：

```text
actual code modification
```

Verification 仍负责：

```text
independent validation
```

---

# 下一步能力演进

## R002-2 Agent Retry Loop

当 Reviewer 输出 retry_planning 时：

```text
reviewer
→ planner retry
→ executor refresh
→ reviewer second pass
```

---

## R002-3 Agent Decision Log

记录每个 agent 的：

* input
* output
* decision
* reason
* timestamp

---

## R002-4 Planner + Skill Selector 合并

让 Planner 使用 R001 的 Skill Tree：

```text
task
→ skill selector
→ planner
→ execution plan
```

---

# 最终目标

```text
Workbench = 可拆解、可执行、可复核、可记忆、可升级的 AI 软件组织系统
```
