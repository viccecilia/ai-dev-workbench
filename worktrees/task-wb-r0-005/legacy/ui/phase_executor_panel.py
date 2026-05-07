# 合并到 ui/dev_console.py 用
# 依赖：
# from scripts.phase_goal_service import list_phases
# from scripts.phase_executor import run_phase_executor_once, run_phase_until_blocked

def render_phase_executor_panel():
    st.subheader("阶段自治执行器")

    phases = list_phases()
    if not phases:
        st.info("暂无阶段，请先在阶段自治主干中创建阶段。")
        return

    phase_options = [f"{p['phase_code']}｜{p['phase_name']}｜{p['status']}" for p in phases]
    selected = st.selectbox("选择要执行的阶段", phase_options, key="phase_exec_select")
    phase_code = selected.split("｜")[0]

    project_root = st.text_input("执行用项目根目录", value="", key="phase_exec_root")
    max_tasks = st.number_input("本轮最多连续执行任务数", min_value=1, max_value=10, value=3, step=1)

    c1, c2 = st.columns(2)

    with c1:
        if st.button("执行当前阶段下一任务", use_container_width=True):
            if not project_root.strip():
                st.warning("请先填写项目根目录。")
            else:
                try:
                    result = run_phase_executor_once(phase_code, project_root.strip())
                    st.session_state["phase_executor_result"] = result
                    st.success("已执行一项。")
                except Exception as e:
                    st.error(f"执行失败：{e}")

    with c2:
        if st.button("连续执行直到阻塞", use_container_width=True):
            if not project_root.strip():
                st.warning("请先填写项目根目录。")
            else:
                try:
                    result = run_phase_until_blocked(
                        phase_code=phase_code,
                        project_root=project_root.strip(),
                        max_tasks=int(max_tasks),
                    )
                    st.session_state["phase_executor_result"] = result
                    st.success("阶段执行器已完成本轮。")
                except Exception as e:
                    st.error(f"执行失败：{e}")

    result = st.session_state.get("phase_executor_result")
    if result:
        st.markdown("### 阶段执行结果")
        st.json(result)
