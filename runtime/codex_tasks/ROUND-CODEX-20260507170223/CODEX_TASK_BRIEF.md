# Codex Task Brief

Generated At: `2026-05-07T17:02:47`

Round ID: `ROUND-CODEX-20260507170223`

## Project Blueprint Context

# Project Blueprint Status

Generated At: `2026-05-07T15:38:18`

## Current Blueprint Phase

- phase: `stabilization`
- confidence: `high`
- strategy: `refinement`
- strategy_round_type: `FIX_ROUND`

## Progress Counters

- total_rounds: `30`
- accepted_rounds: `29`
- failed_rounds: `0`
- blocked_rounds: `1`
- ready_rounds: `0`
- running_rounds: `0`

## Completed Modules

- Goal to round generator
- General local action verification
- Round result archive
- Local action registry and executor

## Current Layer

Stabilization and polish layer

## Latest Round

- round_id: `ROUND-AUTO-032`
- status: `accepted`
- task_id: `TASK-AUTO-032-LOCAL-ACTION`
- execution_mode: `local_action`

## Round Summary Evidence

- summaries_count: `1`
- recent_summaries: `ROUND-AUTO-032`

## Next Recommendation

- decision: `repair`
- reason: Blocked rounds exist and no ready round is available; resolve queue blockers first.

## Sync Sources

- PROJECT_PROGRESS.json
- runtime/results/*/ROUND_SUMMARY.md


## Round Goal

# ROUND-CODEX-20260507170223

Goal ID: `GOAL-UI-20260507170223`

Goal Name: 创建一个新的 Codex 测试 round。

Execution Mode: `codex`

User task:

```text
创建一个新的 Codex 测试 round。
项目路径：
sandbox_projects/showcase_page_v1/
创建文件：
- index.html
- styles.css
- README.md
主题：
Workbench HTML 展示页面
页面目标：
做一个静态 HTML 展示页，用来介绍 Workbench 的能力和执行闭环。
页面内容必须包含：
1. 首屏标题：AI Dev Workbench
2. 一段简介：说明它可以从任务输入开始，生成 round，调用 Codex，观察文件变化，执行 verification，并通过 Gate 给出最终结论
3. 一个“执行流程”区域，展示这些步骤：
   - 任务录入
   - Round 生成
   - Codex 执行
   - codex_output 生成
   - Observer 文件变化
   - Verification 验证
   - Scope Scanner 范围检查
   - Gate 判定
   - Queue 最终收敛
4. 一个“状态说明”区域，展示：
   - 等待
   - 运行中
   - 完成
   - 失败
   - 跳过
5. 一个“适合场景”区域，列出 4 个使用场景
6. 一个 FAQ 区域
重点验证：
- Codex 能真实创建新文件夹和 3 个文件
- UI_ACTIVE_RUN 锁定本轮 round
- Dashboard 局部刷新能显示阶段变化
- observer 只把本项目文件归为 task_changed_files
- scope scanner 只检查 sandbox_projects/showcase_page_v1/
- Gate 最终 accepted，或给出明确失败原因
- queue 最终不能停留 running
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
重点是：每次都换一个新目录，比如：
sandbox_projects/showcase_page_v1/
sandbox_projects/showcase_page_v2/
sandbox_projects/showcase_page_v3/
```

Expected output requested by user/goal:

```text
sandbox_projects/showcase_page_v1/index.html
```


## Task List

# TASK LIST

- TASK-CODEX-20260507170223
- execution_mode: codex

## Execution Task

Use Codex to complete the user-submitted task described in `ROUND_GOAL.md`.

## Test Task

Run the smallest relevant verification for the change. If the task cannot be safely executed, write a blocked result with the reason.

## Acceptance Task

Write the required Codex output package and wait for Workbench intake, verification, and Gate.


## Allowed Scope

See `CODEX_ALLOWED_SCOPE.md`.

## Forbidden Scope

See `CODEX_FORBIDDEN_SCOPE.md`.

## Acceptance Criteria

See `CODEX_ACCEPTANCE.md`.

## Output Contract

See `CODEX_OUTPUT_CONTRACT.md`.

## Required Output Quality Rules

- Read `CODEX_OUTPUT_CONTRACT.md` before writing any output artifact.
- Use every required markdown heading exactly as written.
- Do not replace `## Verification Result` with `## Verification Notes`.
- Do not write a generic completion summary. Include changed file paths, verification command(s), verification result, risks/unfinished work, and next recommendation.
- Make `ROUND_SUMMARY.md`, `PATCH_SUMMARY.md`, `RESULT.json.files_changed`, and `TASK_RESULTS/{TASK_ID}_RESULT.md` consistent with the same task file paths.

## Execution Rule

Read this task package as the source of truth. Do not rely on chat context for hidden requirements.
