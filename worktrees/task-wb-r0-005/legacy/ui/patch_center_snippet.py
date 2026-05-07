# 合并到 ui/dev_console.py 用
# 依赖：
# from pathlib import Path
# from scripts.ai_patch_engine import build_patch_prompt, parse_patch_json
# from scripts.ai_patch_preview import build_unified_diff, read_file_text
# from scripts.ai_patch_executor import apply_replace_file_patch, rollback_file
# from scripts.validation_service import validate_python_file

def render_patch_center():
    st.subheader("AI Patch Center")

    project_root = st.text_input("Patch 项目根目录", value="")
    target_file = st.text_input("目标文件（相对路径）", value="")
    task_title = st.text_input("Patch 任务标题", value="")

    old_code = ""
    if project_root and target_file:
        full_path = Path(project_root) / target_file
        old_code = read_file_text(full_path)
        if old_code:
            st.caption(f"已读取：{full_path}")

    if st.button("生成 Patch 提示词", use_container_width=True):
        if not target_file:
            st.warning("请先填写目标文件。")
        else:
            prompt = build_patch_prompt(task_title=task_title, target_file=target_file, current_code=old_code)
            st.session_state["patch_prompt"] = prompt
            st.success("Patch 提示词已生成。")

    prompt = st.session_state.get("patch_prompt", "")
    if prompt:
        st.text_area("Patch 提示词", value=prompt, height=300)

    patch_json_text = st.text_area("把 ChatGPT 返回的 Patch JSON 粘贴到这里", value="", height=260)

    if st.button("预览 Diff", use_container_width=True):
        try:
            patch = parse_patch_json(patch_json_text)
            diff = build_unified_diff(old_code, patch["new_code"], patch["target_file"])
            st.session_state["patch_json"] = patch
            st.session_state["patch_diff"] = diff
            st.success("Diff 已生成。")
        except Exception as e:
            st.error(f"Patch 解析失败：{e}")

    diff = st.session_state.get("patch_diff", "")
    if diff:
        st.code(diff, language="diff")

    if st.button("应用 Patch", use_container_width=True):
        try:
            patch = st.session_state.get("patch_json")
            if not patch:
                st.warning("请先预览 Diff。")
            else:
                result = apply_replace_file_patch(project_root, patch)
                st.session_state["patch_apply_result"] = result
                st.success("Patch 已应用。")
                st.json(result)
        except Exception as e:
            st.error(f"应用 Patch 失败：{e}")

    apply_result = st.session_state.get("patch_apply_result")
    if apply_result:
        if st.button("语法验证", use_container_width=True):
            result = validate_python_file(project_root, apply_result["target_file"])
            st.session_state["patch_validation_result"] = result
            if result["ok"]:
                st.success("语法验证通过。")
            else:
                st.error("语法验证失败。")
            st.json(result)

        if st.button("回滚 Patch", use_container_width=True):
            backup = apply_result.get("backup", {})
            backup_path = backup.get("backup", "")
            result = rollback_file(project_root, backup_path, apply_result["target_file"])
            st.session_state["patch_rollback_result"] = result
            if result["status"] == "rolled_back":
                st.success("已回滚。")
            else:
                st.error("回滚失败。")
            st.json(result)
