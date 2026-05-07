# -*- coding: utf-8 -*-
from __future__ import annotations

from pathlib import Path
import sys

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.dashboard_state_service import build_dashboard_snapshot
from scripts.round_service import create_round, list_rounds, update_round_status
from scripts.task_import_service import import_tasks_from_markdown
from scripts.task_queue_service import enqueue_round_tasks, list_queue_tasks
from scripts.codex_dispatch_service import dispatch_next_task
from scripts.verification_service import verify_task
from scripts.runtime_state_service import list_runtime_logs
from scripts.task_service import list_tasks
from scripts.init_workbench import main as init_workbench


def _inject_css() -> None:
    st.markdown(
        """
        <style>
        .wb-hero{padding:16px 18px;border:1px solid #e5e7eb;border-radius:16px;background:#f8fafc;margin-bottom:14px;}
        .wb-title{font-size:28px;font-weight:700;margin-bottom:6px;}
        .wb-sub{color:#475569;}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_dashboard() -> None:
    st.markdown('### Dashboard')
    snapshot = build_dashboard_snapshot()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric('总任务', snapshot.get('tasks_total', 0))
    c2.metric('已通过', snapshot.get('tasks_passed', 0))
    c3.metric('失败', snapshot.get('tasks_failed', 0))
    c4.metric('质量分', snapshot.get('quality_score', 0))
    col1, col2 = st.columns([1.2, 1])
    with col1:
        st.markdown('#### 当前轮次')
        st.json(snapshot.get('round_progress') or {'message': '暂无激活轮次'})
        rounds = list_rounds()
        if rounds:
            st.dataframe(pd.DataFrame(rounds), use_container_width=True, hide_index=True)
    with col2:
        st.markdown('#### 运行态')
        st.json(snapshot.get('runtime') or {})
        logs = list_runtime_logs(20)
        if logs:
            st.markdown('#### 最近日志')
            st.dataframe(pd.DataFrame(logs), use_container_width=True, hide_index=True)


def render_round_center() -> None:
    st.markdown('### Round Center')
    with st.form('create_round_form'):
        c1, c2 = st.columns(2)
        round_code = c1.text_input('Round Code', value='R000')
        blueprint_code = c2.text_input('Blueprint Code', value='WB-V4')
        title = st.text_input('Title', value='Workbench 自升级 R000')
        goal = st.text_area('Goal', value='修通母机最小主链路')
        acceptance = st.text_area('Acceptance', value='任务可导入、可入队、可分发、可验收')
        risk = st.text_area('Risk', value='接口签名和旧入口残留')
        submitted = st.form_submit_button('创建 Round', use_container_width=True)
        if submitted:
            try:
                create_round(round_code, title, blueprint_code, goal, acceptance, risk)
                st.success(f'已创建 {round_code}')
            except Exception as exc:
                st.warning(str(exc))

    rounds = list_rounds()
    if rounds:
        st.dataframe(pd.DataFrame(rounds), use_container_width=True, hide_index=True)
        selected = st.selectbox('选择 Round 更新状态', [r['round_code'] for r in rounds])
        status = st.selectbox('新状态', ['planned', 'queued', 'running', 'awaiting_verification', 'passed', 'partial_pass', 'failed'])
        if st.button('更新 Round 状态', use_container_width=True):
            update_round_status(selected, status)
            st.success(f'{selected} -> {status}')


def render_task_center() -> None:
    st.markdown('### Task Center')
    default_md = ROOT / 'tasks' / 'rounds' / 'R000' / 'tasks' / 'TASK-WB-R0-001_统一验证入口与命名.md'
    md_path = st.text_input('任务 Markdown 路径', value=str(default_md))
    round_code = st.text_input('导入到 Round', value='R000')
    blueprint_code = st.text_input('Blueprint Code', value='WB-V4')
    if st.button('导入任务', use_container_width=True):
        result = import_tasks_from_markdown(md_path, round_code=round_code, blueprint_code=blueprint_code)
        st.success(result)
    if st.button('为本轮入队', use_container_width=True):
        count = enqueue_round_tasks(round_code)
        st.success(f'已入队 {count} 个任务')
    tasks = list_tasks(round_code if round_code else None)
    if tasks:
        st.dataframe(pd.DataFrame(tasks), use_container_width=True, hide_index=True)
    queue = list_queue_tasks(round_code)
    if queue:
        st.markdown('#### 当前队列')
        st.dataframe(pd.DataFrame(queue), use_container_width=True, hide_index=True)


def render_codex_center() -> None:
    st.markdown('### Codex Dispatch')
    round_code = st.text_input('调度 Round', value='R000', key='dispatch_round')
    workspace_root = st.text_input('Workspace Root', value=str(ROOT), key='dispatch_root')
    worker_ref = st.text_input('Worker Ref', value='codex-worker-1')
    if st.button('分发下一个任务', use_container_width=True):
        result = dispatch_next_task(round_code, workspace_root, worker_ref=worker_ref)
        st.success(result or '没有待执行任务')


def render_verification_center() -> None:
    st.markdown('### Verification')
    task_code = st.text_input('Task Code', value='TASK-WB-R0-001')
    project_root = st.text_input('Project Root', value=str(ROOT))
    if st.button('执行验收', use_container_width=True):
        result = verify_task(project_root, task_code)
        st.json(result)


def main() -> None:
    init_workbench()
    _inject_css()
    st.markdown('<div class="wb-hero"><div class="wb-title">AI Dev Workbench V4 Slim</div><div class="wb-sub">以状态机为核心的 Plus + Codex + Workbench 母机骨架</div></div>', unsafe_allow_html=True)
    tab1, tab2, tab3, tab4, tab5 = st.tabs(['Dashboard', 'Round Center', 'Task Center', 'Codex Dispatch', 'Verification'])
    with tab1:
        render_dashboard()
    with tab2:
        render_round_center()
    with tab3:
        render_task_center()
    with tab4:
        render_codex_center()
    with tab5:
        render_verification_center()


if __name__ == '__main__':
    main()
