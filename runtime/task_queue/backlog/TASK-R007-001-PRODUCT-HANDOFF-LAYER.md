
# TASK-R007-001-PRODUCT-HANDOFF-LAYER

Round: R007 Product Factory Foundation

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-04-29T09:39:17

Prompt Summary:
停止当前 TASK-R007-001-IDEA-BLUEPRINT-ENGINE 的继续扩展。

当前方向偏差：

你正在朝：
“一句话 idea 自动生成产品”

方向发展。

这不是目标。

-----------------------------------
正确方向
-----------------------------------

Human 深度讨论需求
↓
ChatGPT 输出成熟产品蓝图
↓
Workbench 读取产品蓝图
↓
Workbench 自动拆 round/task
↓
调度 Codex / DeepSeek
↓
验证结果
↓
反馈 ChatGPT

-----------------------------------
立即切换任务
-----------------------------------

执行：

TASK-R007-001-PRODUCT-HANDOFF-LAYER

唯一目标：

让 Workbench 能读取 ChatGPT 已经完成的产品文档，
并自动进入执行层。

-----------------------------------
输入目录
-----------------------------------

runtime/product_docs/

支持读取：

1. PRODUCT_BLUEPRINT.md
2. MVP_SCOPE.md
3. ROUND_PLAN.md
4. TASK_TREE.json

-----------------------------------
Workbench 能力
-----------------------------------

1. 自动识别当前产品
2. 自动识别当前 round
3. 自动识别 task tree
4. 自动生成 execution queue
5. 自动调度 Codex / DeepSeek
6. 自动调用现有 validation system
7. 自动调用 feedback scanner

-----------------------------------
输出
-----------------------------------

runtime/product_execution/

1. EX
