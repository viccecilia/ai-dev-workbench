
# TASK-R008-008-CAPABILITY-MEMORY

Round: TASK-R008

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-04-30T11:43:17

Prompt Summary:
TASK-R008-008-CAPABILITY-MEMORY

目标：
将成功的 execution + replan 策略沉淀为“可复用能力”，让系统逐步变聪明。

必须实现：

1. 在以下情况记录能力：

A. execution 成功（pass）
B. replan 后成功（从 fail → pass）

---

2. 写入：

runtime/capability/
├── CAPABILITY_LIBRARY.json

---

3. 每条能力包含：

{
  "pattern": "...",           # 任务模式（例如：artifact_missing + direct_patch）
  "strategy": "...",          # 使用的 strategy
  "result": "success",
  "artifact_type": "...",
  "usage_count": 1,
  "confidence": 0.5
}

---

4. 在 execution 前：

尝试匹配 pattern：

if match:
    优先使用历史 strategy

---

5. 在成功后：

更新：
- usage_count
- confidence

---

6. 禁止：

- 覆盖旧能力
- 无限制增长（最多保留 100 条）

---

验收标准：

- 第二次执行类似 task 时，strategy 会变化（来自 memory）
- CAPABILITY_LIBRARY.json 有真实增长
