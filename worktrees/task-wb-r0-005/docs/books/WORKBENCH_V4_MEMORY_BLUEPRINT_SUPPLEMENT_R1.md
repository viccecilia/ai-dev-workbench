# Workbench V4 蓝图补充文件
## Memory Database + MD 双层记忆架构补充

版本：R1 Memory Layer 补充版  
日期：2026-04-26

---

# 一、本补充文件目的

本文件用于补充 `WORKBENCH_MOTHER_ENGINE_BLUEPRINT_R1_CONTEXT_V2.md` 中尚未完全展开的 **记忆系统底层逻辑**。

本次补充重点包括：

- 数据库 + Markdown 双层记忆架构
- Lessons Memory 的结构化入库规则
- External Agent Skills 的未来导入规则
- 第一条正式经验：LESSON-0001
- 下一步新增模块：`lesson_writer_service.py`

---

# 二、记忆系统总原则

Workbench 的记忆系统不能只依赖 Markdown，也不能只依赖数据库。

最终采用：

```text
数据库 = 结构化检索层
Markdown / JSONL = 上下文传递层
```

也就是说：

- 数据库负责快速查询、筛选、推荐、状态管理
- Markdown / JSONL 负责给 ChatGPT、Codex、人类阅读和阶段复盘

---

# 三、四类记忆最终结构

## 1. Blueprint Memory：项目蓝图记忆

作用：

- 记录项目总蓝图
- 记录生命树
- 记录泳道图
- 记录当前 Phase / Round / Task
- 让 Workbench 知道项目做到哪里

推荐存储：

```text
memory/blueprint/
├── master_blueprint.json
├── task_registry.json
└── current_state.json
```

数据库对应：

```text
blueprints
dev_rounds
dev_tasks
task_dependencies
```

---

## 2. Lessons Memory：经验记忆

作用：

- 记录踩过的坑
- 记录根因
- 记录解决方案
- 记录是否可复用
- 记录是否应升级成规则或 skill

推荐存储：

```text
memory/lessons/
├── progress_log.jsonl
├── anti_patterns.json
└── debug_patterns.json
```

数据库对应：

```text
lessons_memory
```

---

## 3. Release Memory：成果记忆

作用：

- 记录每轮 Round 成果
- 记录改了哪些文件
- 记录跑通了哪些链路
- 记录是否通过验收
- 记录是否可作为回档点

推荐存储：

```text
memory/releases/
├── R000_summary.md
├── R001_summary.md
└── snapshots/
```

数据库对应：

```text
release_memory
round_archives
verification_runs
```

---

## 4. External Agent Memory：外部 Agent 经验记忆

作用：

- 导入外部优秀 Agent 的 prompt、skills、rules、workflow
- 经过风险审核后转成本地能力
- 后续为 Codex prompt 生成提供经验基础

推荐存储：

```text
memory/external_agents/
├── inbox/
├── reviewed/
├── active/
└── archived/
```

数据库对应：

```text
external_agent_sources
external_agent_skills
agent_risk_reviews
```

原则：

```text
只吸收经验，不直接放权
先进入 inbox
再 reviewed
再 active
危险脚本 / hooks / 未审核命令不得直接执行
```

---

# 四、Lessons Memory 经验入库标准

每条经验必须包含：

```text
lesson_code
title
problem_pattern
root_cause
solution_pattern
source_round
source_task
severity
reusable_score
tags
created_at
```

其中：

- `problem_pattern`：问题表现
- `root_cause`：根因
- `solution_pattern`：解决方案
- `reusable_score`：可复用分数，1-10
- `tags`：用于后续检索和匹配任务

---

# 五、LESSON-0001

## lesson_code

```text
LESSON-0001
```

## title

```text
Python service 必须使用 module 模式运行
```

## problem_pattern

```text
使用 python scripts/xxx.py 运行跨模块 service 时，容易出现 ModuleNotFoundError: No module named 'scripts.xxx'
```

## root_cause

```text
Python 将 scripts/ 目录当作当前运行根目录，导致项目根目录没有作为 package root 加入模块解析路径。
```

## solution_pattern

```text
统一使用 python -m scripts.xxx 的方式运行 Workbench service。
```

## 示例

错误方式：

```powershell
python scripts/result_to_verify_pipeline.py
```

正确方式：

```powershell
python -m scripts.result_to_verify_pipeline
```

## severity

```text
medium
```

## reusable_score

```text
9
```

## tags

```text
python,module-import,workbench-service,anti-pattern
```

## 是否升级为规则

```text
YES
```

规则：

```text
所有 scripts/ 下存在跨模块 import 的服务，默认使用 python -m scripts.xxx 启动。
```

---

# 六、下一步新增模块

## 文件

```text
scripts/lesson_writer_service.py
```

## 作用

该模块负责：

- 创建 / 补齐 `lessons_memory` 表
- 写入 LESSON-0001
- 防止重复写入
- 同步写入 `memory/lessons/progress_log.jsonl`
- 后续支持将 pipeline 错误、verification 失败、成功模式写入经验库

---

# 七、后续扩展方向

`lesson_writer_service.py` 后续应扩展为：

```text
pipeline error → lesson candidate
verification failed → debug pattern
round passed → round lesson tree
external agent import → skill candidate
```

最终形成：

```text
问题出现
→ Workbench 识别
→ 查询旧经验
→ 生成修复 task
→ Codex 执行
→ 验证通过
→ 更新经验库
```

这将成为 Workbench 自我进化能力的核心之一。
