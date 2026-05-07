# 阶段运行中心说明

## 这批核心文件做什么
- 程序启动时自动确保 dev_tasks 和阶段表存在
- 自动生成 P0 任务
- 自动创建 PHASE-P0
- 自动把 TASK-P0-* 绑定到 PHASE-P0
- 支持一键自动运行当前阶段

## 最短接法
1. 把 scripts/ 下 4 个文件复制到项目
2. 在 ui/dev_console.py 顶部加：
   from scripts.workbench_startup import run_startup_bootstrap
   from scripts.phase_goal_service import list_phases, list_phase_tasks
   from scripts.phase_autorunner import run_active_phases
3. 把 ui/phase_runtime_panel.py 的 render_phase_runtime_panel() 复制进去
4. 在 render_dev_console() 最后挂：
   st.markdown('<div class="wb-card">', unsafe_allow_html=True)
   render_phase_runtime_panel()
   st.markdown('</div>', unsafe_allow_html=True)

## 想要程序一打开就自动建好
在 dev_console.py 里加一次：
if "startup_bootstrap_done" not in st.session_state:
    st.session_state["startup_bootstrap_done"] = True
    st.session_state["startup_bootstrap_result"] = run_startup_bootstrap("TASK-P0-")
