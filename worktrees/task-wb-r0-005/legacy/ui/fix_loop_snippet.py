# 合并到 ui/dev_console.py 用
# 依赖：
# from scripts.ai_fix_loop_service import auto_fix_loop
import streamlit as st

def render_fix_loop_center():
    st.subheader("自动修复循环")

    project_root = st.text_input("自动修复项目根目录", value="", key="fix_root")
    target_file = st.text_input("自动修复目标文件", value="", key="fix_target")
    task_title = st.text_input("自动修复任务标题", value="", key="fix_task")
    custom_command = st.text_input("修复后额外验证命令（可选）", value="", key="fix_cmd")
    max_rounds = st.number_input("最大自动修复轮数", min_value=1, max_value=5, value=2, step=1)

    if st.button("启动自动修复循环", use_container_width=True):
        if not project_root.strip() or not target_file.strip():
            st.warning("请先填写项目根目录和目标文件。")
        else:
            try:
                result = auto_fix_loop(
                    project_root=project_root.strip(),
                    target_file=target_file.strip(),
                    task_title=task_title.strip(),
                    custom_command=custom_command.strip(),
                    max_rounds=int(max_rounds),
                )
                st.session_state["auto_fix_loop_result"] = result
                if result["ok"]:
                    st.success("自动修复成功。")
                else:
                    st.error("自动修复未完成。")
            except Exception as e:
                st.error(f"自动修复执行失败：{e}")

    result = st.session_state.get("auto_fix_loop_result")
    if result:
        st.json(result)
