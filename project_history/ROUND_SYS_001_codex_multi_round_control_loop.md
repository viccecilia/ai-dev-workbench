# ROUND-SYS-001：Codex Multi-Round Control Loop Console Target

Date: 2026-05-04

## 0. System Round 定位

本文件定义 Workbench 的系统级目标：

```text
让 Workbench 不再一个 task 一个 task 地喂 Codex，
而是通过 Round Queue + Gate + Observer + Verification，
连续、可控、可暂停地驱动 Codex 多轮执行。
```

目标不是让 Codex 自己连续乱跑，而是：

```text
Workbench 放行一轮
Codex 执行一轮
Workbench 验证一轮
Workbench 决定是否进入下一轮
```

---

## 1. System Goal

实现一个最小可用的多轮联动控制台能力：

```text
读取 Round Queue
选择下一个 ready round
运行前置校验
生成 Codex Task Brief
触发或准备 Codex 执行
导入 Codex Result
扫描真实文件变化
运行 Verification Gate
生成 Next Allowed Action
通过后解锁下一轮
失败则停止
```

最终目标：

```text
Workbench drives Codex forward one verified round at a time.
```

---

## 2. Operating Model

```text
Codex executes.
Workbench governs.
Human decides.
```

角色分工：

```text
ChatGPT：战略、蓝图、任务拆解
Workbench：队列、边界、验证、证据、下一步授权
Codex：代码执行、局部修改、测试运行
Human：最终授权、关键判断、方向调整
```

---

## 3. Core Architecture

## 3.1 Round Queue

路径建议：

```text
workbench_execution_queue/queue.json
```

示例：

```json
{
  "mode": "controlled_loop",
  "stop_on_failure": true,
  "max_rounds_per_run": 2,
  "rounds": [
    {
      "round_id": "ROUND-GOV-001",
      "status": "ready",
      "depends_on": []
    },
    {
      "round_id": "ROUND-GOV-002",
      "status": "blocked",
      "depends_on": ["ROUND-GOV-001"]
    }
  ]
}
```

---

## 3.2 Round Package

每个 Round 必须具备：

```text
ROUND_GOAL.md
TASK_LIST.md
ALLOWED_SCOPE.md
FORBIDDEN_SCOPE.md
VERIFICATION_PLAN.md
ACCEPTANCE_CRITERIA.md
STATUS.json
```

一个 Round 至少包含：

```text
1 个 execution task
1 个 test task
1 个 acceptance task
```

---

## 3.3 Runtime Outputs

Workbench 每轮应生成或读取：

```text
runtime/iteration_loop/CURRENT_ROUND.json
runtime/iteration_loop/EXECUTION_BOUNDARY.md
runtime/iteration_loop/CODEX_TASK_BRIEF.md
runtime/iteration_loop/LAST_CODEX_RESULT.json
runtime/iteration_loop/NEXT_ALLOWED_ACTION.md
runtime/observer/LATEST_FILE_CHANGES.json
runtime/observer/ACTION_TIMELINE.md
runtime/verification/VERIFICATION_RESULT.json
runtime/verification/VERIFICATION_RESULT.md
runtime/verification/ACCEPTANCE_RESULT.json
runtime/verification/ACCEPTANCE_RESULT.md
```

---

## 4. Multi-Round Control Flow

```text
1. pick next ready round
2. load round package
3. run pre-execution validator
4. generate execution boundary
5. generate Codex task brief
6. mark round running
7. send brief to Codex or prepare prompt
8. wait for / import Codex result
9. scan real file changes
10. compare changes with allowed / forbidden scope
11. run verification gate
12. generate acceptance result
13. generate next allowed action
14. if accepted, unlock dependent rounds
15. if failed / blocked, stop loop
```

---

## 5. Task Breakdown

## TASK-SYS-001-001：Round Queue Runner MVP

### Type

execution

### Goal

新增或升级一个队列执行器，使 Workbench 可以从 `queue.json` 中选择下一个 ready round。

### Suggested File

```text
scripts/round_queue_runner.py
```

### Requirements

实现：

```python
load_queue()
pick_next_ready_round()
mark_round_status(round_id, status)
unlock_dependent_rounds(round_id)
```

### Completion Evidence

```text
能读取 queue.json
能找到 ready round
能把 ready 改成 running
能在 accepted 后解锁依赖 round
空队列不崩溃
```

---

## TASK-SYS-001-002：Single Round Orchestration

### Type

execution

### Goal

实现单轮控制流程，让 Workbench 能完整处理一个 Round。

### Suggested Function

```python
run_single_round(round_id)
```

### Required Steps

```text
load round package
run validator
generate task brief
mark running
import codex result
run observer
run verification
write next allowed action
mark accepted / failed / blocked
```

### Completion Evidence

```text
能完整跑一个 round 的状态流
失败时能写明失败原因
成功时能写入 accepted
```

---

## TASK-SYS-001-003：Controlled Loop Runner

### Type

execution

### Goal

实现可控连续执行能力。

### Suggested Function

```python
run_controlled_loop(max_rounds=2, stop_on_failure=True)
```

### Logic

```python
def run_controlled_loop(max_rounds=2, stop_on_failure=True):
    rounds_run = 0
    while rounds_run < max_rounds:
        round_id = pick_next_ready_round()
        if not round_id:
            break

        result = run_single_round(round_id)
        rounds_run += 1

        if result.status not in ["accepted", "completed"]:
            if stop_on_failure:
                break

        unlock_dependent_rounds(round_id)
```

### Completion Evidence

```text
一次运行最多跑 max_rounds 个 round
失败后自动停止
成功后自动解锁下一轮
不会无限循环
```

---

## TASK-SYS-001-004：Control Room Buttons And Status Binding

### Type

execution

### Goal

把系统控制能力接入 UI 控制台。

### UI Buttons

```text
Run Next Round
Run Controlled Loop
Pause / Freeze
Refresh State
```

### Display

```text
当前 running round
已完成 round 数
blocked round 数
last worker result
next allowed action
stop-on-failure policy
```

### Safety Rule

按钮只能调用 Workbench runner，不允许直接绕过 validator 调 Codex。

### Completion Evidence

```text
按钮能触发对应 runner
UI 能刷新最新状态
失败状态能显示原因
不会跳过 validator
```

---

## TASK-SYS-001-005：System Acceptance And Failure Cases

### Type

test / acceptance

### Goal

验证 Workbench 已具备最小多轮联动能力。

### Test Cases

```text
1. no ready round：显示无可执行任务，不崩溃
2. one valid ready round：执行并 accepted
3. first round accepted：dependent round 自动变 ready
4. verification failed：当前 round failed，loop 停止
5. forbidden file touched：当前 round blocked / failed，loop 停止
6. max_rounds_per_run=2：最多只跑两轮
```

### Acceptance Criteria

```text
Workbench 可以选择下一轮
Workbench 可以阻止不合格 round
Workbench 可以生成 Codex task brief
Workbench 可以导入 Codex result
Workbench 可以检查真实文件变化
Workbench 可以根据验证结果决定 accepted / failed / blocked
Workbench 可以成功后解锁下一轮
Workbench 可以失败后停止
Workbench UI 能展示当前状态和 next allowed action
```

---

## 6. Stop Conditions

必须停止的情况：

```text
pre-execution validation failed
Codex result missing
forbidden scope touched
required test output missing
verification failed
acceptance failed
next allowed action is stop / blocked / request human decision
max_rounds_per_run reached
```

---

## 7. Control Room Target View

控制台最终应显示：

```text
顶部：当前 Round / 当前状态 / Next Allowed Action
左侧：Round Queue 状态分组
中间：当前 Round Pipeline
右侧：Codex Context / File Changes / Verification / Gate Decision
底部：Action Timeline
按钮：Run Next Round / Run Controlled Loop / Pause / Refresh
```

---

## 8. Definition of Done

本系统轮完成时，Workbench 应该从：

```text
人工一个 task 一个 task 喂 Codex
```

升级为：

```text
人工准备 Round Queue
Workbench 连续调度 Round
Codex 执行
Workbench 验证
Workbench 决定是否继续
```

最终验收句：

```text
用户点击一次 Run Controlled Loop，Workbench 可以在不跳过验证的前提下，连续推进 1-2 个 Round，并在失败时自动停止。
```

