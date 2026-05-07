# WORKBENCH V4 MEMORY BLUEPRINT MASTER R2

版本：R2 Full Replacement Edition  
日期：2026-04-27

---

# 一、蓝图定位

本文件 **完全替换**：

- WORKBENCH_V4_MEMORY_BLUEPRINT_SUPPLEMENT_R1.md
- WORKBENCH_V4_MEMORY_BLUEPRINT_SUPPLEMENT_R2.md

这是当前 Workbench Memory / Skill / Capability 的统一母蓝图。

当前系统定位：

```text
AI CTO Operating System
```

不是普通 AI IDE。

系统目标：

```text
持续吸收能力
持续执行任务
持续验证结果
持续沉淀经验
持续规划下一轮进化
```

---

# 二、系统总架构

```text
Human
↓
ChatGPT（战略层）
↓
Workbench（调度层）
↓
Codex（执行层）
↓
Verification（裁判层）
↓
Lessons / Archive（长期记忆层）
```

---

# 三、核心原则

## 1. 数据库 = 结构化检索层

负责：

- 查询
- 状态管理
- task routing
- skill routing
- verification tracking
- release tracking

---

## 2. Markdown / JSON / JSONL = 上下文传递层

负责：

- ChatGPT
- Codex
- 人类阅读
- round review
- capability review

---

## 3. 外部能力吸收原则

```text
只吸收经验
不直接放权
```

流程：

```text
inbox
→ reviewed
→ active
```

危险脚本不得直接执行。

---

# 四、五层记忆系统

---

## 1. Blueprint Memory

作用：

- 项目蓝图
- phase tracking
- round tracking
- task dependency

目录：

```text
memory/blueprint/
```

数据库：

- blueprints
- dev_rounds
- dev_tasks
- task_dependencies

---

## 2. Lessons Memory

作用：

- 错误经验
- root cause
- reusable patterns
- anti patterns

目录：

```text
memory/lessons/
```

数据库：

- lessons_memory

---

## 3. Release Memory

作用：

- round archive
- rollback
- snapshot
- release verification

目录：

```text
memory/releases/
```

数据库：

- release_memory
- round_archives
- verification_runs

---

## 4. External Agent Memory

作用：

吸收优秀 agent workflow。

目录：

```text
memory/external_agents/
├── inbox/
├── reviewed/
├── active/
└── archived/
```

数据库：

- external_agent_sources
- external_agent_skills
- agent_risk_reviews

---

## 5. Skill Tree Memory

作用：

把 skills 从文件堆积升级为：

- 可索引
- 可匹配
- 可注入
- 可升级

目录：

```text
memory/skills/
├── architecture/
├── planning/
├── execution/
├── debugging/
├── verification/
├── context/
├── memory/
├── review/
└── index/
```

index：

- skill_registry.json
- skill_tree.md

---

# 五、R000 已完成

```text
Blueprint
→ Round
→ Task
→ Queue
→ Dispatch
→ Context
→ Result
→ Verification
→ Archive
→ Autonomous Loop
```

结果：

```text
8/8 passed
quality = 100
```

---

# 六、R001 已完成

---

## R001-1 External Agent Import

```text
scan
→ inbox
→ review
→ extract
→ active
→ verify
```

---

## R001-2 Batch Agent Import

当前已吸收：

- entity["software","OpenHands","AI software engineering agent"]
- SWE-Agent
- Aider
- Continue
- AutoGPT
- GPT-Pilot

结果：

```text
6 agents
18 active skills
```

---

## R001-3 Skill Tree

数据库新增：

- skill_tree_path
- skill_level
- parent_skill
- inject_scope
- task_tags
- priority

---

## R001-4 Runtime Skill Injection

```text
task
→ skill match
→ selected_skills.json
→ CODEX_CONTEXT_SKILLS.md
→ inject CODEX_CONTEXT.md
```

---

# 七、当前技能树

树干：

- architecture
- planning
- execution
- debugging
- verification
- context
- memory
- review

---

树叶：

- architecture/system_design
- planning/task_decomposition
- execution/safe_patch
- execution/minimal_patch
- debugging/traceback_repair
- verification/test_feedback_loop
- context/context_pack
- context/retrieval
- memory/lesson_memory
- review/code_review

---

# 八、Codex 执行规则

selected skills：

```text
优先建议
不是硬限制
```

Codex：

可以自由工程判断。

但必须：

```text
result.json 解释偏离原因
```

---

# 九、Capability Review Layer（下一阶段）

当前唯一任务：

```text
R001-5
```

新增：

- capability_review_service.py
- CAPABILITY_REVIEW_REQUEST.md
- NEXT_ROUND_RECOMMENDATION.md
- SYSTEM_CAPABILITY_MAP.md

---

# 十、Capability Review 目标

每轮不仅判断：

```text
代码是否成功
```

还要判断：

```text
新增了什么能力
哪些是树干
哪些是树枝
哪些是树叶
哪些进入 lessons
下一轮做什么
```

---

# 十一、未来 R002

未来才进入：

```text
Multi-Agent Layer
```

例如：

- Planner Agent
- Skill Router Agent
- Executor Agent
- Review Agent
- Verification Agent
- Memory Agent

---

# 十二、明确禁止重复开发

不要重复：

- external agent import
- batch import
- skill tree
- runtime injection

这些已经完成。

当前只做：

```text
Capability Review Layer
```

---

# 最终一句话定义

```text
Workbench = 可持续吞噬能力、自我验证、自我进化的 AI 软件组织系统
```

