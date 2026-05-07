# AI Dev Workbench 母机总控协议说明书
## Plus + Workbench + Codex 的蓝图驱动开发闭环

生成日期：2026-04-26  
版本：Workbench V4 / R1 前置规划增强版

---

# 一、总定位

AI Dev Workbench 不是普通本地开发工具，而是一台围绕：

- ChatGPT Plus：规划、蓝图、阶段审核
- Workbench：任务管理、状态机、验收、记忆、归档
- Codex：局部执行、代码修改、结果回传

构建的 AI 软件开发母机。

核心目标是：

```text
ChatGPT 负责方向
Workbench 负责秩序
Codex 负责执行
本地测试负责硬验收
经验库负责长期进化
```

最终形成：

```text
生命树 / 蓝图 / 泳道
→ Round / Task 拆解
→ Codex 分发执行
→ Workbench 本地验收
→ Round 级别经验沉淀
→ 阶段压缩包归档
→ ChatGPT 阶段审核
→ 下一轮升级
```

---

# 二、最高开发原则

## 2.1 先筋骨，再血肉，再皮肤，再智能

Workbench 和 DaDa 平台都必须按层推进，不允许跳层乱做。

```text
筋骨层：数据库、状态机、底层通路、表关系、API/service
血肉层：各端功能、业务动作、页面功能
皮肤层：UI、样式、交互体验、SaaS统一设计
智能层：Agent、自动派单、自动验收、自主修复
```

以 DaDa 平台为例：

```text
Round 1 不应该先美化 UI
Round 1 应该先打通订单主链路：
orders_main
→ order_pool
→ dispatch_assignments
→ execution_events
→ settlement
```

底层通路不通，页面再漂亮也是假的。

---

## 2.2 Round 是闭环单位，Task 是执行单位

### Task
Task 用于执行具体改动。

Task 只记录：

- 当前状态
- 修改文件
- 测试结果
- 错误日志
- result.json

### Round
Round 才是值得沉淀和归档的单位。

Round 必须满足：

```text
可闭环
可验证
可回档
可归档
可沉淀经验
```

不应该每个小 task 都沉淀一次知识。  
经验库应该在 Round 完成后按“树枝”沉淀，而不是按“叶子”碎片沉淀。

---

## 2.3 经验库要像树，不要像碎片

错误的经验记录方式：

```text
经验1：改了一个函数
经验2：改了一个按钮
经验3：新增一个字段
```

正确的经验树方式：

```text
订单主链路经验树
├── 数据库表关系
├── 状态流转
├── 发布通路
├── 接单通路
├── 执行通路
├── 财务通路
└── 常见坑与解决方案
```

未来遇到一个叶子问题，例如：

```text
order_pool 没同步
```

Workbench 应该能拉出整条树枝：

```text
订单主链路
→ publish_page
→ orders_main
→ order_pool
→ status_main
→ pool_status
→ hall / calendar / dashboard / finance
```

这才是有效记忆。

---

# 三、底层逻辑总蓝图

## 3.1 四层分工

| 层级 | 名称 | 角色定位 | 主要产物 |
|---|---|---|---|
| L1 | ChatGPT Plus 规划层 | 输出生命树、项目蓝图、泳道图、阶段计划、阶段审核 | Blueprint、Round Plan、Task Plan、Review |
| L2 | Workbench 总控层 | 管理任务、状态机、调度、验证、日志、记忆、归档 | Dashboard、状态机、报告、压缩包 |
| L3 | Codex 执行层 | 在隔离工作区中执行具体 task | 修改代码、result.json、自测说明 |
| L4 | Memory / Archive 层 | 沉淀经验、成果、踩坑记录、外部 agent 经验 | lessons、release、agent skills |

---

## 3.2 Workbench 主链路

```text
Round
→ Task
→ Queue
→ Dispatch
→ Worktree
→ Codex Work
→ Result Import
→ Verification
→ Status Refresh
→ Round Summary
→ Archive Package
→ ChatGPT Review
```

当前已完成主干：

```text
Round → Task → Queue → Dispatch → Worktree → Runtime → Dashboard → Verification
```

下一步重点补齐：

```text
Result Import → Memory Engine → Archive Service → Agent Import Center
```

---

# 四、系统生命树

```text
AI Dev Workbench V4
├── 1. Blueprint Center 蓝图中心
│   ├── 生命树
│   ├── 项目蓝图
│   ├── 模块结构
│   └── 阶段计划
│
├── 2. Round / Task Center 任务中心
│   ├── Round 管理
│   ├── Task 导入
│   ├── Task 队列
│   └── Task 状态机
│
├── 3. Codex Dispatch Center 执行中心
│   ├── 任务分发
│   ├── worker 绑定
│   ├── worktree 创建
│   └── result.json 要求
│
├── 4. Verification Center 验收中心
│   ├── 语法检查
│   ├── import 检查
│   ├── py_compile
│   ├── 指定测试命令
│   └── 业务规则检查
│
├── 5. Memory Engine 记忆系统
│   ├── Blueprint Memory 项目记忆
│   ├── Lessons Memory 经验记忆
│   ├── Release Memory 成果记忆
│   └── External Agent Memory 外部经验记忆
│
├── 6. Archive Center 归档中心
│   ├── Round summary
│   ├── source snapshot
│   ├── verification report
│   └── ChatGPT review package
│
└── 7. Agent Import Center 外部能力吸收中心
    ├── agent inbox
    ├── risk review
    ├── skill extraction
    ├── active agent library
    └── prompt/rule/skill 复用
```

---

# 五、生命周期泳道图

```text
ChatGPT Plus             Workbench                    Codex                     Memory / Archive
 |                           |                          |                              |
 | 生成生命树/蓝图/泳道        |                          |                              |
 |-------------------------->|                          |                              |
 |                           | 导入蓝图 / Round / Task    |                              |
 |                           |-------------------------->|                              |
 |                           | 入队 queued               |                              |
 |                           |                          |                              |
 |                           | Dispatch task             |                              |
 |                           |-------------------------> |                              |
 |                           | 创建 worktree             |                              |
 |                           |                          | 执行代码修改                  |
 |                           |                          | 自测                          |
 |                           |                          | 生成 result.json              |
 |                           | <-------------------------|                              |
 |                           | 导入结果 / 验证             |                              |
 |                           | 更新 task 状态              |                              |
 |                           | 写 runtime log             |                              |
 |                           |-------------------------->| 写 Round lessons tree         |
 |                           | Round 完成判断             |                              |
 |                           | 打包 archive package       |                              |
 | <--------------------------|                          |                              |
 | ChatGPT 阶段审核            |                          |                              |
 | 输出下一轮计划              |                          |                              |
```

---

# 六、任务粒度协议 TGP

## 6.1 一个 Task = 一个可验证的小闭环

Task 不应该太碎，也不应该太粗。

错误示例：太碎

```text
TASK-001 改按钮颜色
TASK-002 改按钮 hover
TASK-003 改按钮 padding
```

错误示例：太粗

```text
TASK-001 完成整个财务系统
```

正确示例：

```text
TASK-001 result.json 导入 → task 状态更新 → verification 触发
```

---

## 6.2 Task 拆解标准

一个合格 Task 应满足至少 4 条：

```text
1. 是否形成明确小闭环？
2. 是否通常修改 2~6 个文件？
3. 是否可以在 20~90 分钟完成？
4. 是否可以独立验证？
5. 是否不会污染太多上下文？
```

---

## 6.3 Round 拆解标准

一个 Round 是一个中层能力闭环，通常持续 2~7 天。

Round 不按零件拆，而按“筋骨 / 血肉 / 皮肤 / 智能”的层级拆。

示例：

```text
R000：母机基础骨架
R001：母机结果闭环层
R002：母机记忆系统层
R003：Agent Import 层
R004：自动并行执行层
```

---

## 6.4 Phase 拆解标准

Phase 是更大的项目阶段，通常持续 1~4 周。

```text
P0：母机 MVP
P1：半自动开发闭环
P2：多 Agent 并行
P3：自主经验进化
```

---

# 七、ChatGPT → Workbench 标准输入格式

为避免自然语言交流不稳定，ChatGPT 输出必须遵守以下协议。

---

## 7.1 PROJECT_BLUEPRINT.md 标准格式

```markdown
# PROJECT_BLUEPRINT

## 1. 项目目标
- 解决什么问题
- 目标用户
- 最终价值

## 2. 系统生命树
- L0 总系统
- L1 模块
- L2 子模块
- L3 关键能力

## 3. 核心模块说明
| 模块 | 作用 | 输入 | 输出 | 依赖 | 风险 |
|---|---|---|---|---|---|

## 4. 数据结构总图
- 核心表
- 核心字段
- 核心状态
- 表关系

## 5. 生命周期泳道图
- 角色
- 动作
- 状态变化
- 数据落点

## 6. 阶段拆分
| Phase | 目标 | 主要 Round | 验收标准 |
|---|---|---|---|

## 7. 成功标准
- 业务成功标准
- 技术成功标准
- 可验收标准
```

---

## 7.2 ROUND_PLAN.md 标准格式

```markdown
# ROUND_PLAN

## Round Code
R001

## Round 名称
母机结果闭环层

## Round 类型
筋骨层 / 血肉层 / 皮肤层 / 智能层

## 本轮目标
本轮要打通什么闭环能力。

## 输入依赖
当前已有能力。

## 输出结果
本轮完成后必须产生什么能力。

## 涉及模块
- scripts/xxx.py
- ui/xxx.py
- memory/xxx

## 任务列表
| Task Code | 名称 | 目标 | 验收方式 | 优先级 |
|---|---|---|---|---|

## 风险点
本轮最容易出错的地方。

## 验收标准
如何证明本轮完成。

## 回档标准
什么情况下必须回滚。
```

---

## 7.3 TASK.md 标准格式

```markdown
# TASK

## Task Code
TASK-WB-R1-001

## Task Name
Codex Result Service

## Round
R001

## Priority
High / Medium / Low

## Agent Type
backend / ui / test / docs / reviewer

## 背景
为什么要做这个任务。

## 当前问题
当前缺口或 bug。

## 本任务目标
完成一个可验证的小闭环。

## 输入文件
- scripts/task_service.py
- scripts/workbench_db.py

## 输出文件
- scripts/codex_result_service.py

## 允许修改范围
- scripts/
- ui/dev_console.py 的指定区域

## 禁止事项
- 不要重构无关模块
- 不要改变已跑通的 dispatch 主链
- 不要删除历史任务数据

## 实施步骤
1. ...
2. ...
3. ...

## tests_to_run
```bash
python -m py_compile scripts/codex_result_service.py
python -m scripts.run_task_folder_pipeline
```

## 验收标准
- result.json 能被读取
- task 状态能从 running 变成 codex_done
- runtime log 有记录

## result.json 要求
本任务完成后，Codex 必须输出 result.json。
```

---

# 八、Workbench → Codex 标准输出格式

Workbench 给 Codex 的每轮指令必须是“短上下文 + 明确任务”。

文件建议：

```text
worktrees/task-xxx/CODEX_CONTEXT.md
```

标准格式：

```markdown
# CODEX_CONTEXT

## 1. 当前任务
Task Code:
Task Name:
Round:

## 2. 当前目标
本轮只完成什么。

## 3. 项目上下文摘要
只写与当前任务相关的最小背景。

## 4. 相关文件
- path1
- path2

## 5. 必读经验
从 memory/lessons 中提取最近相关经验。

## 6. 禁止踩坑
- 不要调用旧 phase_executor
- 无 Git 环境使用普通 worktree
- 重复导入任务使用 INSERT OR IGNORE

## 7. 修改边界
允许修改：
禁止修改：

## 8. 测试命令
```bash
...
```

## 9. 必须输出
- 修改代码
- 自测结果
- result.json
```

---

# 九、Codex → Workbench 标准回传格式

Codex 每轮必须在 worktree 中输出：

```text
result.json
```

标准格式：

```json
{
  "task_code": "TASK-WB-R1-001",
  "round_code": "R001",
  "status": "codex_done",
  "summary": "完成 Codex Result Service，支持扫描 worktrees 下的 result.json 并写入 task_results。",
  "files_changed": [
    "scripts/codex_result_service.py",
    "ui/dev_console.py"
  ],
  "files_created": [
    "scripts/codex_result_service.py"
  ],
  "files_deleted": [],
  "tests_run": [
    "python -m py_compile scripts/codex_result_service.py"
  ],
  "test_result": "passed",
  "self_check": {
    "syntax": "passed",
    "import": "passed",
    "manual_notes": "本任务未改动 dispatch 主链"
  },
  "lessons_candidate": [
    {
      "type": "pattern",
      "title": "result.json 作为 Codex 与 Workbench 的唯一交接物",
      "detail": "避免直接依赖长对话上下文，所有执行结果必须结构化回写。"
    }
  ],
  "risk_notes": [],
  "error_text": ""
}
```

---

# 十、Workbench → ChatGPT 阶段审核格式

每个 Round 完成后，Workbench 要生成一个阶段审核包。

## 10.1 ChatGPT Review Package 组成

目录：

```text
archives/R001_review_package/
```

必须包含：

```text
ROUND_REVIEW.md
ROUND_SUMMARY.md
ROUND_LESSONS_TREE.md
ROUND_VERIFICATION_REPORT.md
CHANGED_FILES_MANIFEST.md
SOURCE_CHANGED_ONLY.zip
OPTIONAL_FULL_SOURCE_SNAPSHOT.zip
NEXT_RECOMMENDATION.md
```

---

## 10.2 哪些文件用源码压缩包，哪些文件用 MD 概况

为了节省 ChatGPT 扫描成本：

### 必须打包源码的部分

只打包本轮改动过的源文件：

```text
SOURCE_CHANGED_ONLY.zip
```

里面只放：

```text
本轮新增文件
本轮修改文件
本轮删除文件清单
相关测试文件
```

### 不需要打包源码的部分

未改动的大模块不要压缩源文件，改用 MD 概况：

```text
UNCHANGED_MODULE_OVERVIEW.md
```

例如：

```text
本轮未改动 dispatch 主链
本轮未改动 task importer
本轮未改动 dashboard 主结构
```

### 可选完整快照

完整源代码快照只在以下情况生成：

```text
阶段完成
重大重构前
重大重构后
准备回档点
准备长期归档
```

文件：

```text
OPTIONAL_FULL_SOURCE_SNAPSHOT.zip
```

---

# 十一、每次压缩包配套 MD 说明文件标准

每个压缩包必须配一个同名 MD 说明文件。

例如：

```text
SOURCE_CHANGED_ONLY.zip
SOURCE_CHANGED_ONLY.md
```

---

## 11.1 SOURCE_CHANGED_ONLY.md 内容

```markdown
# SOURCE_CHANGED_ONLY 说明

## 1. 压缩包用途
说明这个压缩包给 ChatGPT 看什么。

## 2. 对应 Round
R001

## 3. 对应任务
- TASK-WB-R1-001
- TASK-WB-R1-002

## 4. 本轮改动文件
| 文件 | 动作 | 原因 | 对应 Task |
|---|---|---|---|

## 5. 改动摘要
说明本轮代码做了什么。

## 6. 重点请审核
告诉 ChatGPT 重点看哪些文件、哪些函数、哪些链路。

## 7. 不需要审核
说明哪些部分本轮没改，不需要浪费上下文。

## 8. 已跑测试
列出测试命令和结果。

## 9. 已知问题
列出还没解决的问题。

## 10. 下一步建议
Workbench 给出的下一轮建议。
```

---

## 11.2 ROUND_SUMMARY.md 内容

```markdown
# ROUND_SUMMARY

## Round
R001

## 本轮目标
本轮原计划打通什么闭环。

## 实际完成
实际完成了什么。

## 未完成
哪些没有完成。

## 状态机结果
- passed:
- partial:
- failed:

## 打通的链路
用流程图描述。

## 本轮是否形成回档点
YES / NO

## 回档点位置
archives/R001/...

## 是否建议进入下一轮
YES / NO / CONDITIONAL
```

---

## 11.3 ROUND_LESSONS_TREE.md 内容

```markdown
# ROUND_LESSONS_TREE

## 本轮经验树名称
例如：Result Layer 闭环经验树

## 主干
本轮解决的核心问题。

## 树枝
- 接口设计
- 状态流转
- 验证方式
- 常见坑
- 可复用模式

## 叶子
具体错误、具体函数、具体修法。

## 可升级为规则
哪些经验应写入 anti_patterns 或 debug_patterns。

## 可升级为 skill
哪些经验可以变成 agent skill。
```

---

## 11.4 ROUND_VERIFICATION_REPORT.md 内容

```markdown
# ROUND_VERIFICATION_REPORT

## 验收范围
本轮验证了哪些能力。

## 测试命令
| 命令 | 结果 |
|---|---|

## 通过项
列表。

## 失败项
列表。

## 部分通过项
列表。

## 失败原因分析
说明。

## 是否阻塞下一轮
YES / NO

## 建议处理方式
继续 / 回滚 / 补 task。
```

---

## 11.5 NEXT_RECOMMENDATION.md 内容

```markdown
# NEXT_RECOMMENDATION

## 当前判断
是否建议进入下一轮。

## 下一轮建议 Round
R002

## 下一轮目标
描述。

## 建议任务
| Task | 目标 | 优先级 |
|---|---|---|

## 风险提醒
说明。

## 需要 ChatGPT 审核的问题
列出希望 ChatGPT 判断的问题。
```

---

# 十二、回档点标准

## 12.1 什么时候必须保存回档点

以下情况必须保存：

```text
一个 Round 通过后
一个 Phase 通过后
重大数据库结构调整前
重大数据库结构调整后
大规模 UI 改造前
大规模自动化能力接入前
```

---

## 12.2 回档点必须包含

```text
source_changed_only.zip
full_snapshot.zip 可选
runtime_db_snapshot.sqlite 可选
round_summary.md
verification_report.md
lessons_tree.md
manifest.json
```

---

## 12.3 回档点 manifest.json

```json
{
  "archive_id": "R001_20260426",
  "round_code": "R001",
  "created_at": "2026-04-26",
  "status": "passed",
  "changed_files_zip": "SOURCE_CHANGED_ONLY.zip",
  "full_snapshot_zip": "OPTIONAL_FULL_SOURCE_SNAPSHOT.zip",
  "summary_md": "ROUND_SUMMARY.md",
  "verification_md": "ROUND_VERIFICATION_REPORT.md",
  "lessons_md": "ROUND_LESSONS_TREE.md",
  "can_rollback": true,
  "recommended_next_round": "R002"
}
```

---

# 十三、R1 下一阶段实操目标

## R1 名称

```text
R1：母机闭环层
```

## R1 目标

让 Workbench 从“会派工”升级为：

```text
会收工
会验收
会记忆
会归档
会生成 ChatGPT 审核包
```

---

## R1 任务

```text
TASK-WB-R1-001：Codex Result Service
TASK-WB-R1-002：Memory Engine
TASK-WB-R1-003：Archive Service
TASK-WB-R1-004：Round Auto Refresh
TASK-WB-R1-005：Agent Import Center
TASK-WB-R1-006：ChatGPT Review Package Generator
TASK-WB-R1-007：PPP/TGP 模板中心
```

---

# 十四、当前不要急着做的事

以下内容放到后续 R2/R3：

```text
Git worktree
自动 merge
真正调用 Codex API
复杂多 agent 并行
UI 大规模美化
无人值守全自动运行
```

当前最重要的是：

```text
派工 → 收工 → 验收 → 记忆 → 归档 → ChatGPT 审核
```

---

# 十五、最终目标

Workbench 最终要成为：

> 一台能持续吸收经验、持续生成任务、持续派发 Codex、持续验收、持续归档、持续进化的 AI 软件开发母机。

它的核心价值不是“自动乱改代码”，而是：

```text
有蓝图
有层级
有任务
有验收
有记忆
有回档
有阶段审核
有经验复利
```

这才是成功率最高的 AI 开发方式。
