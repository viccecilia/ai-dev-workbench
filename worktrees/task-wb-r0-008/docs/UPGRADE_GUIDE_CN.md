
# 一次升级到最后：函数级改法

## 覆盖这些文件
- scripts/task_generator.py
- scripts/phase_goal_service.py
- scripts/phase_task_planner.py
- scripts/phase_initializer.py
- scripts/phase_autobind.py
- scripts/workbench_startup.py
- scripts/phase_executor.py
- scripts/phase_autorunner.py
- ui/dev_console.py

## 按钮在什么函数里
### render_task_generator_panel()
- 初始化任务表
- 生成开发任务

### render_plus_jobs()
- 生成 Plus 上传包
- 下载提示词

### render_plus_sync()
- 同步 Plus 回传结果

### render_project_explainer()
- 生成本地项目说明

### render_fix_loop_center()
- 启动自动修复循环

### render_phase_runtime_panel()
- 启动时自动建任务与阶段
- 执行当前阶段下一任务
- 连续执行直到阻塞
- 打开页面自动连续运行

## 关键函数做什么
### ensure_runtime_bootstrap_once()
页面第一次打开时自动：
- 建 dev_tasks
- 生成 P0 任务
- 建 PHASE-P0
- 自动绑定 TASK-P0-* 到 PHASE-P0

### get_phase_tasks_df(phase_code)
联表读取阶段任务，显示：
- 任务编号
- 标题
- 概述
- 状态
- 关联文件

### run_phase_executor_once(phase_code, project_root)
执行当前阶段的下一任务。

### run_phase_until_blocked(phase_code, project_root, max_tasks)
连续执行多个任务，直到：
- 某个任务失败
- 需要人工处理
- 达到 max_tasks

## 最短使用路径
1. 覆盖文件
2. 运行 streamlit
3. 看“阶段运行中心”
4. 确认 PHASE-P0 和任务已经自动生成
5. 先点“执行当前阶段下一任务”
6. 再点“连续执行直到阻塞”
7. 最后再勾“打开页面自动连续运行”
