# Codex Execution Handoff Principles（固定协作模板）

日期：2026-04-27  
阶段：R002 完成后新增执行原则  
用途：固定我与 Codex 的协作方式，避免上下文膨胀、重复解释、误扫全仓、误改业务逻辑。

---

# 一、为什么建立这个原则

过去常见问题：

```text
每次开新窗口
→ 重新解释整个项目
→ Codex扫描整个仓库
→ 速度越来越慢
→ 容易 reconnect
→ 容易误改 backend
→ 上下文越来越脏
```

典型错误：

```text
把整个 planfome 项目重新喂给 Codex
```

结果：

- scan 时间变长
- token 消耗变大
- 更容易断线
- 更容易误修改非目标模块

---

# 二、正确架构

```text
ChatGPT = 战略层
Workbench = 调度/记忆层
Codex = 执行层
Verification = 审查层
Archive = 长期记忆层
```

Codex 不负责记忆整个项目。

Codex 只负责：

```text
当前 task 执行
```

---

# 三、永远不要再给 Codex 整个项目上下文

❌ 错误方式：

```text
这是我的整个 planfome 项目，请阅读全部代码...
```

---

✅ 正确方式：

只提供：

```text
1. 当前 task
2. 当前允许修改范围
3. 当前禁止修改范围
4. 当前参考文件
5. 输出路径
```

---

# 四、固定 Codex 输入模板

每次新窗口统一使用：

```text
Project Path:
C:\PycharmProjects\pythonProject - 1\planfome

Current Task:
TASK-XXX

Goal:
具体目标

Only scan:
portal_driver/
driver_app/
ui/

Reference Files:
xxx.md
xxx.html
xxx_report.md

DO NOT TOUCH:
backend logic
DB
API
parser
order lifecycle
location backend
upload backend

Output:
runtime/results/TASK-XXX/
```

---

# 五、UI Task 专属模板

```text
UI ONLY TASK

Allowed:
layout
css
component
navigation
card design
spacing
mobile shell

Forbidden:
backend
database
api
parser
workflow
status logic
```

---

# 六、真实项目执行链路

```text
Codex
↓
planfome/runtime/results/
↓
Workbench importer
↓
Workbench review
↓
Retry / Next Task
```

---

# 七、固定导入命令

```powershell
python -m scripts.target_project_result_importer --task TASK-XXX
```

---

# 八、固定审查命令

```powershell
python -m scripts.codex_result_review_bridge --task TASK-XXX
```

---

# 九、什么时候必须开新窗口

出现以下情况立刻换窗口：

```text
Reconnecting...
stream disconnected...
扫描越来越慢
开始重复扫描全仓
开始重新理解旧上下文
```

原则：

```text
ChatGPT 长记忆
Codex 短执行记忆
Workbench 长期结构化记忆
```

---

# 十、必须沉淀的上下文资产

不要重复解释，直接引用资产：

```text
Blueprint.md
Feature Blueprint.md
HTML Demo
Gap Report
Review Report
Change History
```

例如 Driver：

```text
DRIVER_FEATURE_BLUEPRINT.md
Driver_UI_DEMO_V1.html
DRIVER_UI_TOKEN_GAP_REPORT.md
```

---

# 十一、任务完成后必须记录

```text
docs/change_history/
```

记录：

- 修改文件
- 修改内容
- 风险
- 回滚点
- 下一步

---

# 十二、核心原则（一句话）

```text
不要让 Codex 理解整个世界。
只让 Codex 完成当前任务。
```

这条原则未来适用于：

- DaDa Dispatch Platform
- Driver App
- Workbench 自身
- 新 SaaS 项目
- 未来 AI 产品

