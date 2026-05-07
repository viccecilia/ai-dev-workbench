# 合并到 ui/dev_console.py 用
# 依赖：
# from scripts.phase_goal_service import (
#     ensure_phase_tables, create_phase_goal, list_phases, list_phase_tasks
# )
# from scripts.phase_task_planner import plan_phase_tasks_from_dev_tasks
# from scripts.phase_autopilot import run_single_phase_step, review_phase_completion

def render_phase_autopilot_panel():
    st.subheader("阶段自治主干")

    if st.button("初始化阶段表", use_container_width=True):
        ensure_phase_tables()
        st.success("阶段表已初始化。")

    st.markdown("### 新建阶段目标")
    c1, c2 = st.columns(2)
    with c1:
        phase_code = st.text_input("阶段代码", value="PHASE-P0")
        phase_name = st.text_input("阶段名称", value="P0 四端主链路打通")
        priority = st.selectbox("优先级", ["P0", "P1", "P2", "P3"], index=0)
    with c2:
        auto_mode = st.selectbox("执行模式", ["semi_auto", "auto"], index=0)
        prefix = st.text_input("任务前缀", value="TASK-P0-")
        max_rounds = st.number_input("阶段最大自动轮次", min_value=1, max_value=10, value=2, step=1)

    goal_summary = st.text_area(
        "阶段目标",
        value="从旅行社下单开始，把四端主链路打通，统一 qid / order_id / order_code 思路，四端主要环节无致命 bug。",
        height=120,
    )
    done_definition = st.text_area(
        "阶段完成定义",
        value="旅行社端能创建并发布订单；车公司端能接单并派车；司机端能读取任务并执行节点；平台端能查看状态；orders / order_pool / dispatch_assignments / order_execution_events 数据一致。",
        height=120,
    )

    if st.button("创建阶段并自动挂载任务", use_container_width=True):
        try:
            create_phase_goal(
                phase_code=phase_code.strip(),
                phase_name=phase_name.strip(),
                goal_summary=goal_summary.strip(),
                done_definition=done_definition.strip(),
                priority=priority,
                auto_mode=auto_mode,
                allowed_paths=[],
                forbidden_paths=[],
                max_rounds=int(max_rounds),
            )
            result = plan_phase_tasks_from_dev_tasks(phase_code.strip(), prefix.strip())
            st.success("阶段已创建，并已挂载任务。")
            st.json(result)
        except Exception as e:
            st.error(f"创建失败：{e}")

    st.markdown("### 当前阶段列表")
    phases = list_phases()
    if not phases:
        st.info("暂无阶段。")
        return

    phase_options = [f"{p['phase_code']}｜{p['phase_name']}｜{p['status']}" for p in phases]
    selected = st.selectbox("选择阶段", phase_options)
    selected_phase_code = selected.split("｜")[0]

    selected_phase = next((p for p in phases if p["phase_code"] == selected_phase_code), None)
    if selected_phase:
        st.json(selected_phase)

    st.markdown("### 当前阶段任务")
    phase_tasks = list_phase_tasks(selected_phase_code)
    if phase_tasks:
        import pandas as pd
        st.dataframe(pd.DataFrame(phase_tasks), use_container_width=True, hide_index=True)
    else:
        st.info("当前阶段下暂无任务。")

    a1, a2 = st.columns(2)

    with a1:
        if st.button("单步执行下一个任务", use_container_width=True):
            try:
                result = run_single_phase_step(selected_phase_code)
                st.session_state["phase_step_result"] = result
                st.success("已执行一步。")
            except Exception as e:
                st.error(f"执行失败：{e}")

    with a2:
        if st.button("阶段整体验收", use_container_width=True):
            try:
                result = review_phase_completion(selected_phase_code)
                st.session_state["phase_review_result"] = result
                if result["pass_flag"]:
                    st.success("阶段通过。")
                else:
                    st.warning("阶段暂未通过。")
            except Exception as e:
                st.error(f"验收失败：{e}")

    if st.session_state.get("phase_step_result"):
        st.markdown("### 最近一步执行结果")
        st.json(st.session_state["phase_step_result"])

    if st.session_state.get("phase_review_result"):
        st.markdown("### 阶段验收结果")
        st.json(st.session_state["phase_review_result"])
