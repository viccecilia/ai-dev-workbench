# ROUND-UI-001：Workbench Execution Control Room Shell

Date: 2026-05-04

## 0. Round 定位

本轮目标不是做漂亮首页，而是把 Workbench 控制台升级为 **Execution Control Room**。

它应该让用户一眼看到：

```text
Codex 当前在干什么
上一轮 Codex 做了什么
Workbench 是否允许它继续
如果不允许，为什么不允许
```

本轮只做 UI 控制台壳层和只读展示，不修改执行链路。

---

## 1. Round Goal

将当前 `ui/workbench_control_room.py` 升级为一个可用的执行治理控制台，具备以下区域：

```text
顶部：Execution Header
左侧：Round Queue
中间：Current Round Pipeline
右侧：Evidence Panel
底部：Action Timeline
```

核心原则：

```text
看得见任务
看得见执行
看得见证据
看得见是否允许继续
```

---

## 2. Allowed Scope

只允许修改或新增：

```text
ui/workbench_control_room.py
ui/workbench_styles.py
ui/components/  如项目已有该目录，可新增 UI 组件文件
```

只允许只读读取：

```text
runtime/iteration_loop/
runtime/validation/
runtime/verification/
runtime/observer/
runtime/results/
workbench_execution_queue/
```

---

## 3. Forbidden Scope

禁止修改：

```text
scripts/execution_engine_switch.py
scripts/round_orchestrator.py
scripts/pre_execution_validator.py
scripts/tool_call_action_applier.py
scripts/local_action_runner.py
runtime/kernel/
数据库文件
执行器逻辑
Codex / DeepSeek API 调用逻辑
```

禁止行为：

```text
不要改变现有执行链路
不要改变任务执行方式
不要写数据库
不要自动触发 Codex
不要做营销型 dashboard
不要做大面积 KPI 卡片堆叠
不要把 AI 聊天窗口作为页面核心
```

---

## 4. Task Breakdown

## TASK-UI-001-001：建立安全读取层与状态 Badge

### Type

execution

### Goal

为控制台建立稳定的只读数据读取函数和统一状态样式，避免 runtime 文件缺失导致页面崩溃。

### Requirements

新增或整理以下工具函数：

```python
read_text_safe(path, default="")
read_json_safe(path, default=None)
file_exists(path)
format_status_badge(status)
```

状态 badge 至少支持：

```text
ready
running
success
failed
blocked
skipped
completed
pending
accepted
```

### Completion Evidence

```text
页面在 runtime 文件缺失时仍能打开
缺失文件显示 empty state
状态 badge 样式统一
无 StreamlitDuplicateElementKey 报错
```

---

## TASK-UI-001-002：实现 Execution Header + Round Queue

### Type

execution

### Goal

实现页面顶部状态条和左侧 Round 队列视图。

### Header 显示

```text
Current Round
Current Status
Next Allowed Action
Last Verification
Stop-on-Failure Policy
```

优先读取：

```text
runtime/iteration_loop/CURRENT_ROUND.json
runtime/iteration_loop/NEXT_ALLOWED_ACTION.md
runtime/verification/VERIFICATION_RESULT.json
workbench_execution_queue/queue.json
```

### Round Queue 分组

```text
Ready
Running
Blocked
Completed
Failed
```

每个 Round 显示：

```text
Round ID
Status
Dependency
Last Updated，如存在
```

### Completion Evidence

```text
有 queue.json 时能展示队列
没有 queue.json 时显示空状态
顶部能显示当前 round 和 next action
```

---

## TASK-UI-001-003：实现 Current Round Pipeline

### Type

execution

### Goal

参考 GitHub Actions 的流水线视图，在中间区域展示当前 Round 的执行流程。

### Pipeline 固定三段

```text
1. Execution Task
2. Test Task
3. Acceptance Task
```

每段状态支持：

```text
pending
running
success
failed
skipped
blocked
```

状态来源优先级：

```text
1. 当前 round STATUS.json
2. runtime/iteration_loop/CURRENT_ROUND.json
3. runtime/verification/VERIFICATION_RESULT.json
4. 文件不存在时使用 pending / unknown
```

失败项需要明显高亮。

### Completion Evidence

```text
中间区域能看到三段 pipeline
失败状态自动高亮
无状态文件时不崩溃
```

---

## TASK-UI-001-004：实现 Evidence Panel

### Type

execution

### Goal

参考 LangSmith Trace，把 Codex 上下文、文件变化、验证结果和 Gate 判断放在右侧证据区。

### Tabs

```text
Codex Context
File Changes
Verification Result
Gate Decision
```

### 读取路径

```text
runtime/iteration_loop/CODEX_TASK_BRIEF.md
runtime/observer/LATEST_FILE_CHANGES.json
runtime/verification/VERIFICATION_RESULT.md
runtime/verification/VERIFICATION_RESULT.json
runtime/iteration_loop/NEXT_ALLOWED_ACTION.md
```

### Display Rules

```text
Markdown 文件用 st.markdown 或 st.code 展示
JSON 文件用 st.json 展示
文件不存在显示 empty state
内容过长时放入可滚动容器或 expander
```

### Completion Evidence

```text
四个 tab 均可正常切换
有文件时展示真实内容
无文件时展示 empty state
```

---

## TASK-UI-001-005：实现 Action Timeline + 页面验收

### Type

test / acceptance

### Goal

实现底部 Action Timeline，并完成本轮 UI 验收。

### Timeline 优先读取

```text
runtime/observer/ACTION_TIMELINE.md
```

不存在时，根据已有文件生成简易 timeline：

```text
context generated
validator passed / failed
codex started
result imported
files changed
tests run
verification passed / failed
next action generated
```

### Acceptance Criteria

```text
UI 可以正常启动
没有 runtime 文件时不报错
有 CURRENT_ROUND.json 时显示当前 Round
有 queue.json 时显示 Round Queue
有 CODEX_TASK_BRIEF.md 时显示 Codex Context
有 LATEST_FILE_CHANGES.json 时显示文件变化
有 VERIFICATION_RESULT.md/json 时显示验证结果
有 NEXT_ALLOWED_ACTION.md 时显示 Gate Decision
没有修改执行器逻辑
没有修改数据库
没有修改 API 调用逻辑
```

---

## 5. Suggested UI Layout

```text
┌──────────────────────────────────────────────────────────────┐
│ Execution Header                                              │
│ Current Round | Status | Next Action | Last Check | Policy     │
├───────────────┬──────────────────────────────┬───────────────┤
│ Round Queue   │ Current Round Pipeline        │ Evidence      │
│               │                              │ Panel         │
│ Ready         │ Execution Task                │ Context       │
│ Running       │ Test Task                     │ File Changes  │
│ Blocked       │ Acceptance Task               │ Verification  │
│ Completed     │                              │ Gate Decision │
├───────────────┴──────────────────────────────┴───────────────┤
│ Action Timeline                                               │
└──────────────────────────────────────────────────────────────┘
```

---

## 6. Codex Instruction

本轮只升级 Workbench Execution Control Room UI。

允许读取 runtime 状态文件并展示，但禁止修改执行链路、数据库、执行器、API 调用逻辑。

页面目标不是漂亮首页，而是 Codex 执行治理控制台。

