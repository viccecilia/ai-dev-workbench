import streamlit as st
# 放到 ui/dev_console.py 顶部 import 后、render_dev_console() 前

def ensure_runtime_bootstrap_once():
    if "startup_bootstrap_done" not in st.session_state:
        st.session_state["startup_bootstrap_done"] = True
        try:
            from scripts.workbench_startup import run_startup_bootstrap
            st.session_state["startup_bootstrap_result"] = run_startup_bootstrap("TASK-P0-")
        except Exception as e:
            st.session_state["startup_bootstrap_result"] = {"error": str(e)}
