# R002-2 Multi-Agent Context Injection

## 目标

把 R002-1 生成的：

```text
runtime/multi_agent/<TASK_ID>/CODEX_MULTI_AGENT_CONTEXT.md
```

自动注入到原有 Codex 上下文：

```text
runtime/codex/CODEX_CONTEXT.md
```

让 Codex 同时获得：

```text
Selected Skills
+
Planner Agent Plan
+
Executor Agent Context
+
Reviewer Agent Recommendation
```

---

## 新增文件

```text
scripts/multi_agent_context_injector_service.py
docs/rounds/R002/R002_2_MULTI_AGENT_CONTEXT_INJECTION.md
```

---

## 推荐运行方式

先运行 R002-1：

```powershell
python -m scripts.multi_agent_orchestrator_service --task TASK-R002-001-DEMO --task-text "Create a minimal smoke test for skill selector service"
```

再运行 R002-2：

```powershell
python -m scripts.multi_agent_context_injector_service --task TASK-R002-001-DEMO
```

默认写入：

```text
runtime/codex/CODEX_CONTEXT.md
```

---

## 可选参数

指定源文件：

```powershell
python -m scripts.multi_agent_context_injector_service --source runtime/multi_agent/TASK-R002-001-DEMO/CODEX_MULTI_AGENT_CONTEXT.md
```

指定目标文件：

```powershell
python -m scripts.multi_agent_context_injector_service --task TASK-R002-001-DEMO --target runtime/codex/CODEX_CONTEXT.md
```

追加模式：

```powershell
python -m scripts.multi_agent_context_injector_service --task TASK-R002-001-DEMO --mode append
```

---

## 成功标志

终端出现：

```text
========== MULTI AGENT CONTEXT INJECTION COMPLETE ==========
[TASK] TASK-R002-001-DEMO
[MODE] replace
[MESSAGE] multi-agent block inserted
[SOURCE] ...
[TARGET] ...
```

同时 `runtime/codex/CODEX_CONTEXT.md` 中出现：

```text
<!-- MULTI_AGENT_CONTEXT:START -->
...
<!-- MULTI_AGENT_CONTEXT:END -->
```

---

## R002-2 完成后的系统链路

```text
task
→ skill selection
→ selected skills
→ planner agent
→ execution plan
→ reviewer recommendation
→ CODEX_MULTI_AGENT_CONTEXT.md
→ CODEX_CONTEXT.md
→ Codex execution
```

---

## 下一步建议：R002-3

把当前手动两步：

```text
multi_agent_orchestrator_service
multi_agent_context_injector_service
```

整合成一个：

```text
round_agent_dispatch_service.py
```

让系统从：

```text
先生成代理上下文，再手动注入
```

升级为：

```text
一次 dispatch 自动完成 planner → reviewer → context injection → codex handoff
```
