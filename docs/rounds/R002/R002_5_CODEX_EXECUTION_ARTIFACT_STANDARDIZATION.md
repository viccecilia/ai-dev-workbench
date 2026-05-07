# R002-5 Codex Execution Artifact Standardization Layer

## 目标

补齐 R002-4 暴露的问题：

```text
Reviewer Bridge 找不到 result.json
```

这说明系统还缺少统一执行产物层。

本轮新增：

```text
scripts/codex_execution_artifact_service.py
```

## 标准产物路径

所有任务执行后，统一收敛到：

```text
runtime/results/{task}/
├── result.json
├── patch.diff
├── logs.txt
└── verification.json
```

## 使用方式

### 1. 没有真实 Codex result 时

先创建标准占位产物：

```powershell
python -m scripts.codex_execution_artifact_service --task TASK-R002-003-DEMO
```

这会生成：

```text
runtime/results/TASK-R002-003-DEMO/result.json
```

状态为：

```text
pending_codex_execution
```

### 2. 有真实 Codex result 时

导入并标准化：

```powershell
python -m scripts.codex_execution_artifact_service `
  --task TASK-R002-003-DEMO `
  --result-path path/to/real/result.json
```

## 和 R002-4 的关系

完成 R002-5 后，R002-4 可以稳定运行：

```powershell
python -m scripts.codex_result_review_bridge `
  --task TASK-R002-003-DEMO `
  --result-path runtime/results/TASK-R002-003-DEMO/result.json
```

## 本轮意义

以前：

```text
Codex 输出在哪里不确定
```

现在：

```text
所有下游统一读取 runtime/results/{task}/result.json
```

这为后续：

- Reviewer 二次复核
- Retry
- Archive
- Release Memory
- Capability Review

提供了固定入口。
