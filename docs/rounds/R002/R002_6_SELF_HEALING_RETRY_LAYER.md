# R002-6 Self-Healing Retry Layer

## 目标

让 Reviewer / Artifact Review 的结果不再只是“失败报告”，而是自动转成下一步动作：

```text
review failed / pending / warning
→ infer reason
→ choose retry strategy
→ generate retry plan
→ produce next commands
```

## 新增文件

```text
scripts/self_healing_retry_service.py
```

## 输入来源

服务会自动读取：

```text
runtime/codex_result_review/{task}/codex_result_review.json
runtime/results/{task}/verification.json
runtime/results/{task}/result.json
runtime/round_agent_dispatch/{task}/round_agent_dispatch_report.json
```

## 输出

```text
runtime/retry/{task}/
├── retry_plan.json
└── RETRY_PLAN.md
```

## 使用方式

```powershell
python -m scripts.self_healing_retry_service --task TASK-R002-003-DEMO
```

## 当前策略类型

```text
execute_codex_first
standardize_artifacts_then_review
regenerate_context_and_redispatch
add_or_rerun_verification
rebuild_execution_plan
reviewer_guided_retry
archive_or_manual_review
```

## 本轮意义

R002-1 到 R002-5 已经完成：

```text
planning
→ pre-review
→ context injection
→ dispatch
→ artifact standardization
→ post-review bridge
```

R002-6 补上：

```text
failure / pending result
→ retry strategy
→ next action
```

这使系统开始具备 Self-Healing 的早期形态。
