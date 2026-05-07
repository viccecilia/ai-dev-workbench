
# TASK-R007-001-IDEA-BLUEPRINT-ENGINE

Round: R007 Product Factory Foundation

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-04-29T09:33:01

Prompt Summary:
执行 TASK-R007-001-IDEA-BLUEPRINT-ENGINE

唯一目标：
构建 Product Factory 的第一层能力：

Idea → Blueprint → MVP → Task Decomposition

-----------------------------------
严格限制
-----------------------------------

1. 不直接生成产品代码
2. 不调用 Codex
3. 不创建 UI
4. 不进入自动 deployment
5. 不修改 R006 系统
6. 不重构 workbench

-----------------------------------
输入
-----------------------------------

支持用户输入：

"I want to build X"

例如：

- I want to build a SaaS CRM
- I want to build a Chrome plugin
- I want to build a local AI tool
- I want to build a marketplace
- I want to build a scheduling platform

-----------------------------------
系统自动输出
-----------------------------------

生成：

runtime/product_factory/

1. PRODUCT_BLUEPRINT.md
2. MVP_SCOPE.md
3. TASK_BREAKDOWN.json
4. PRODUCT_RISK_REPORT.md

-----------------------------------
PRODUCT_BLUEPRINT.md
-----------------------------------

必须包含：

- product name
- product type
- target users
- core problem
- core features
- monetization model
- technical architecture
- databas
