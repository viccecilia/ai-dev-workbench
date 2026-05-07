# TASK-R004-002B_STREAMLIT_TASK_QUEUE_ONLY
# PROJECT CONTEXT - MUST FOLLOW

This is a Python + Streamlit Workbench.

Current main UI file:
ui/workbench_control_room.py

Do NOT create React / JSX / JS / CSS files.
Do NOT create web/workbench/src.
Do NOT invent project structure.

Only modify:
ui/workbench_control_room.py

Use:
Python + Streamlit + JSON runtime files only.
## Goal
Add a simple task queue engine inside existing Streamlit file.

## Project Reality
This project is Python + Streamlit.
There is no React.
There is no web/workbench/src.
Do not create JS/JSX files.

## Modify Only
ui/workbench_control_room.py

## Required
Add a new tab:
Round Runner

Use only:
- Python
- Streamlit
- JSON files under runtime/rounds/

## Do Not Create
- React components
- hooks
- services
- CSS files
- web/workbench/src

## Features
1. Text area to paste task list
2. Save queue to runtime/rounds/{round_id}/TASK_QUEUE.json
3. Show queue table
4. Run Next Task button
5. Save ROUND_RUN_LOG.json
6. Generate ROUND_SUMMARY_FOR_CHATGPT.md

## Output
Return exact Python code blocks only.