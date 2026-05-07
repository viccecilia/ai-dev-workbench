# 合并到 ui/dev_console.py 用
# 依赖：
# from scripts.workbench_startup import run_startup_bootstrap
# from scripts.phase_goal_service import list_phases, list_phase_tasks
# from scripts.phase_autorunner import run_active_phases

def render_phase_runtime_panel():
    st.subheader("阶段运行中心")

    c1, c2 = st.columns(2)
    with c1:
        if st.button("启动时自动建任务与阶段", use_container_width=True):
            try:
                result = run_startup_bootstrap("TASK-P0-")
                st.session_state["phase_bootstrap_result"] = result
                st.success("启动初始化完成。")
            except Exception as e:
                st.error(f"初始化失败：{e}")

    with c2:
        project_root = st.text_input("阶段自动运行项目根目录", value="", key="phase_runtime_root")
        if st.button("自动运行当前阶段", use_container_width=True):
            if not project_root.strip():
                st.warning("请先填写项目根目录。")
            else:
                try:
                    result = run_active_phases(project_root.strip(), max_tasks_per_phase=3)
                    st.session_state["phase_runtime_result"] = result
                    st.success("阶段自动运行已执行。")
                except Exception as e:
                    st.error(f"自动运行失败：{e}")

    boot = st.session_state.get("phase_bootstrap_result")
    if boot:
        st.markdown("### 最近初始化结果")
        st.json(boot)

    phases = list_phases()
    if phases:
        st.markdown("### 当前阶段列表")
        import pandas as pd
        st.dataframe(pd.DataFrame(phases), use_container_width=True, hide_index=True)

        selected = st.selectbox(
            "查看阶段任务",
            [f"{p['phase_code']}｜{p['phase_name']}" for p in phases],
            key="phase_runtime_view"
        )
        phase_code = selected.split("｜")[0]
        tasks = list_phase_tasks(phase_code)
        if tasks:
            st.dataframe(pd.DataFrame(tasks), use_container_width=True, hide_index=True)

    runtime = st.session_state.get("phase_runtime_result")
    if runtime:
        st.markdown("### 最近自动运行结果")
        st.json(runtime)
