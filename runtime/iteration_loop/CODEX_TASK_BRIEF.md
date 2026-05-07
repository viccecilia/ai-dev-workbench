# Codex Task Brief

Round: `ROUND-CODEX-20260507182452`

## Round Goal

# ROUND-CODEX-20260507182452

Goal ID: `GOAL-UI-20260507182452`

Goal Name: 创建一个新的 Codex 测试 round。

Execution Mode: `codex`

User task:

```text
创建一个新的 Codex 测试 round。
项目路径：
sandbox_projects/showcase_page_v2/
创建文件：
- index.html
- styles.css
- README.md
主题：
Workbench 执行闭环展示页面 v2
页面内容必须包含：
1. 首屏标题：AI Dev Workbench
2. 简介：从任务输入到 Codex 执行、observer、verification、scope scanner、Gate、queue 收敛的完整流程
3. 执行流程区域：
   - 任务录入
   - Round 生成
   - Codex 执行
   - codex_output 生成
   - Intake 归档
   - Observer 文件变化
   - Verification 验证
   - Scope Scanner 范围检查
   - Gate 判定
   - Queue 最终收敛
4. 状态说明区域：
   - 等待
   - 运行中
   - 完成
   - 失败
   - 跳过
5. Workbench 能力区域，列出：
   - 动态 scope
   - 文件变化分类
   - 输出契约检查
   - Gate 收敛
   - Dashboard 局部刷新
6. FAQ 区域
本轮重点验证：
- 新 round 不复用旧结果
- UI_ACTIVE_RUN 锁定本轮 round
- Dashboard 只局部刷新状态
- Codex 能真实创建新目录和 3 个文件
- codex_output 能生成
- intake 能在 RESULT.json 缺少 task_id 时自动从 TASK_RESULTS/TASK-..._RESULT.md 推断
- 不再生成或保留多余的 ROUND-CODEX-..._RESULT.md
- observer task_changed_files = 3
- workbench_runtime_files 不误杀
- external_workspace_changes = 0
- scope scanner 通过
- Gate 最终 accepted，或者给出明确的新失败原因
- queue 最终 accepted / failed，不能 running
禁止：
- 不改 ui/
- 不改 tests/
- 不改 scripts/
- 不改 runtime/kernel/
- 不改数据库
- 不接服务器
- 不做并发
- 不接外部 API
- 不改 Workbench 自身代码
```

Expected output requested by user/goal:

```text
sandbox_projects/showcase_page_v2/index.html
```


## Tasks

# TASK LIST

- TASK-CODEX-20260507182452
- execution_mode: codex

## Execution Task

Use Codex to complete the user-submitted task described in `ROUND_GOAL.md`.

## Test Task

Run the smallest relevant verification for the change. If the task cannot be safely executed, write a blocked result with the reason.

## Acceptance Task

Write the required Codex output package and wait for Workbench intake, verification, and Gate.


## Allowed Scope

# Allowed Scope

The generated Codex round must respect the user's requested scope and the repository safety policy.

Target scope from the UI goal:

```text
sandbox_projects/showcase_page_v2/
```

Expected output:

```text
sandbox_projects/showcase_page_v2/index.html
```


## Forbidden Scope

# Forbidden Scope

Do not modify:

- scripts/
- ui/
- runtime/kernel/
- *.db

Do not write API keys, databases, `runtime/kernel/`, or unrelated business code.


## Verification Plan

# Verification Plan

- Codex must produce `RESULT.json`, `PATCH_SUMMARY.md`, `TEST_OUTPUT.md`, `CONCLUSION.md`, `ROUND_SUMMARY.md`, and task results.
- Workbench must intake the Codex output package.
- Workbench verification must pass.
- Gate must pass before the next round can start.


## Acceptance Criteria

# Acceptance Criteria

- target file exists
- target file contains GOAL-UI-20260507182452

- Codex output package exists.
- Workbench Gate marks this round accepted.


## Required Output

Codex should write or update:

```text
runtime/results/ROUND-CODEX-20260507182452/RESULT.json
runtime/results/ROUND-CODEX-20260507182452/PATCH_SUMMARY.md
runtime/results/ROUND-CODEX-20260507182452/CONCLUSION.md
runtime/results/ROUND-CODEX-20260507182452/TEST_OUTPUT.md
```
