# WORKBENCH V4 BLUEPRINT MASTER R3

版本：R3 Strategic Evolution Edition  
日期：2026-04-28  
状态：**当前唯一主蓝图（替换 R2）**

---

# 一、系统最终定位

Workbench 不是：

- AI IDE
- 单 Agent
- Auto Debug Tool
- 普通 Coding Copilot

Workbench 的真实定位是：

```text
AI Software Organization Operating System
```

目标：

```text
持续吸收世界能力
持续验证真实产品
持续沉淀组织经验
持续复制产品能力
最终形成 Autonomous Venture Studio
```

---

# 二、系统总架构

```text
Human（观察者 / 战略审核）
↓
ChatGPT（战略层）
↓
Workbench（组织调度层）
↓
Execution Models（执行层）
↓
Verification Layer（裁判层）
↓
Memory Layer（长期记忆层）
↓
Product Factory（产品复制层）
```

---

# 三、Human 新角色定义

你不再是：

- Debugger
- Patch Writer
- 手动 QA
- Traceback 修复员

你现在是：

```text
Observer
Strategic Reviewer
AI Organization Owner
```

你只观察：

- Capability Growth
- Failure Pattern
- Product Velocity

---

# 四、外部能力战略（重大升级）

旧版本问题：

```text
发现新 agent → 全量吸收 → 系统膨胀
```

R3 新原则：

```text
Knowledge scales infinitely.
Execution stays minimal.
```

---

## Layer A：External Knowledge Archive（无限扩张）

目录：

```text
memory/external_knowledge/
```

仅记录：

- OpenHands
- SWE-Agent
- Aider
- Continue
- AutoGPT
- browser-use
- Devin
- 新论文
- 新 workflow

记录内容：

- 解决什么问题
- 核心机制
- 优势
- 缺点
- 实现方法
- 适用场景

**不直接接入运行层**

---

## Layer B：Validated Skills（有限扩张）

目录：

```text
memory/skills/
```

只有真实验证通过后进入：

- safe_patch
- traceback_repair
- ui_compare
- db_verification
- browser_navigation

---

## Layer C：Runtime Active Skills（极简运行层）

目录：

```text
runtime/selected_skills.json
```

原则：

每轮仅注入少量必要技能。

---

## Layer D：Failed Experiments Memory（新增）

目录：

```text
memory/failed_experiments/
```

记录：

- 为什么失败
- 为什么不适合
- 为什么不吸收

---

## Layer E：Product Pattern Memory（新增）

目录：

```text
memory/product_patterns/
```

沉淀：

- marketplace
- dispatch system
- CRM
- booking
- finance workflow
- driver app

---

# 五、核心 Memory 系统

```text
memory/
├── blueprint/
├── lessons/
├── releases/
├── skills/
├── external_knowledge/
├── failed_experiments/
├── product_patterns/
```

---

# 六、Execution Layer

当前支持：

- Manual ChatGPT
- DeepSeek API
- OpenAI API
- Codex（未来可选）
- Local Model（未来可选）

原则：

```text
模型只是执行器
Workbench 才是大脑
```

---

# 七、Verification Brain（当前核心阶段）

当前最重要升级：

```text
R003-2 Verification Brain
```

---

## TASK-R0032-001

DB Flow Verifier

输出：

- DB_VERIFY_REPORT.md

验证：

- orders_main
- order_pool
- dispatch_assignments
- execution_events
- settlement

---

## TASK-R0032-002

UI Visual Comparator

输出：

- UI_COMPARE_REPORT.md

比较：

- 当前页面截图
- HTML Demo

---

## TASK-R0032-003

Patch Safety Layer

输出：

- PATCH_SUMMARY.md

流程：

```text
patch
→ diff
→ test
→ apply
```

---

## TASK-R0032-004

Auto Lesson Writer

输出：

- LESSONS_LEARNED.md

---

## TASK-R0032-005

Round Auto Handoff

输出：

- ROUND_LOG.md
- NEXT_ROUND.md
- ZIP package

---

## TASK-R0032-006

Control Room Integration

接入：

- Run DB Verify
- Run UI Compare
- Run Patch Safety
- Generate Handoff

---

# 八、观察者 Dashboard（你每天应该看）

---

## 1. Capability Map

```text
Planning
Execution
Verification
Visual QA
Memory
Release
Autonomy
```

---

## 2. Round Progress

当前轮次进度

---

## 3. Failure Wall

重复失败统计

---

## 4. Model Performance

DeepSeek vs OpenAI vs Codex

---

## 5. Product Health

DaDa 当前推进进度

---

## 6. Human Intervention Rate

你的人工介入比例

---

# 九、产品工厂路线

DaDa 不是终点。

DaDa 是训练场。

未来复制：

- SaaS
- Marketplace
- CRM
- Local Service
- Booking
- Finance Tools

---

# 十、长期路线图

## R000

Execution OS

---

## R001

Skill OS

---

## R002

Organization OS

---

## R002.5

Visual Observer

---

## R003

Verification Brain

---

## R004

Self Improving Engineering Organization

系统自动发现组织短板

---

## R005

Multi Product Factory

复制第二产品

---

## R006

External Platform Layer

接入更多 API / 平台 / App

---

## R007

Autonomous Venture Studio

最终目标：

```text
一个人 + AI Organization = 多产品公司
```

---

# 十一、Workbench 宪法

```text
Know everything.
Run lightly.
Verify aggressively.
Learn permanently.
Scale products repeatedly.
```

这就是 Workbench 的长期战略母纲。