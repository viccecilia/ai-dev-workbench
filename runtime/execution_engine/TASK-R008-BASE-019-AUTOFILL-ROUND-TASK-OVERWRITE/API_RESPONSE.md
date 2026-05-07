我来分析当前问题并实现自动填充 round/task 功能。

首先，我需要查看 Workbench 控制台的相关代码。

Workbench 控制台页面路径大概率在 `app/workbench/` 或 `app/pages/` 下，我来定位它。

## 第一步：查找 Workbench 控制台相关文件

让我搜索一下包含 "workbench" 和 "task" 的 Python 文件。根据之前项目结构经验，可能是 `app/workbench/console.py` 或类似位置。我直接查找关键词。

实际上，根据项目典型结构，这很可能是 `app/workbench/console.py` 或 `pages/3_Workbench.py` 形式的页面。让我最小化扫描，只查关键文件。

先从最可能的路径开始：`app/workbench` 目录，或者如果是 Streamlit app，可能是 `app/pages/` 下的文件。但用户要求不要扫描全 repo，所以我基于常见的命名模式猜测。

根据 TASK-R008-BASE-019 的上下文，这应该是前端页面的某个部分。让我直接查找可能包含 round_id 和 current_task 的文件。

我看一下核心文件：`app/main.py` 或 `app/workbench/__init__.py` 和 `app/workbench/console.py`。如果不存在，再搜索更广范围，但不扫描全 repo。

让我先阅读 app 目录结构。

基于典型的多页Streamlit应用结构，workbench页面应该是：`app/pages/3_Workbench.py` 或 `app/pages_workbench.py`，或者是 `app/workbench/` 包。

我直接检查 `app/workbench/console.py` 和 `app/workbench/` 下的文件。

让我实际执行查找。我来查阅 Workbench 控制台相关代码。

<bash>
find app -type f -name "*.py" | grep -i "workbench\|console\|task" | head -20
</bash>