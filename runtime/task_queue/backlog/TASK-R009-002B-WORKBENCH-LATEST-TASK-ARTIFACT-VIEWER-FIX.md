
# TASK-R009-002B-WORKBENCH-LATEST-TASK-ARTIFACT-VIEWER-FIX

Round: # TASK-R009

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-05-03T15:35:20

Prompt Summary:
# TASK-R009-002B-WORKBENCH-LATEST-TASK-ARTIFACT-VIEWER-FIX

## 目标

修复 ui/workbench_control_room.py 的任务读取与产物查看逻辑。

当前问题：
1. 左侧当前任务不能自动读取 runtime/execution_engine/latest_task.txt
2. 运行任务后，产物查看页不能自动显示最近任务目录下的 md/json 文件
3. 最近一次运行有 execution_engine_result.json、API_RESPONSE.md、ACTION_APPLY_RESULT.json，但 UI 显示暂无文件

---

## 必须实现

### 1. 新增/修复 latest_task 读取函数

在 ui/workbench_control_room.py 中新增：

```python
def read_latest_task_id(workspace_root: Path) -> str:
    latest_path = workspace_root / "runtime" / "execution_engine" / "latest_task.txt"
    if latest_path.exists():
        value = latest_path.read_text(encoding="utf-8", errors="ignore").strip()
        if value:
            return value.lstrip("#").strip()
    return ""
