I'll modify `ui/workbench_control_room.py` to add the Round Runner tab with task queue functionality. Here's the implementation:

```python
# Add to the imports section at the top of ui/workbench_control_room.py
import json
import os
from datetime import datetime

# Add the Round Runner tab handler function
def handle_round_runner_tab():
    st.header("🔄 Round Runner")
    
    # Initialize session state for round management
    if 'current_round_id' not in st.session_state:
        st.session_state.current_round_id = None
    if 'task_queue' not in st.session_state:
        st.session_state.task_queue = []
    if 'current_task_index' not in st.session_state:
        st.session_state.current_task_index = 0
    if 'round_log' not in st.session_state:
        st.session_state.round_log = []
    
    # Round ID input
    col1, col2 = st.columns([2, 1])
    with col1:
        round_id = st.text_input(
            "Round ID",
            value=st.session_state.current_round_id or f"round_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            placeholder="Enter unique round identifier"
        )
    with col2:
        if st.button("New Round", use_container_width=True):
            st.session_state.current_round_id = round_id
            st.session_state.task_queue = []
            st.session_state.current_task_index = 0
            st.session_state.round_log = []
            st.rerun()
    
    # Section 1: Task Queue Input
    st.subheader("📝 Task Queue Definition")
    
    # Ensure rounds directory exists
    rounds_dir = "runtime/rounds"
    os.makedirs(rounds_dir, exist_ok=True)
    
    # Create round directory
    if st.session_state.current_round_id:
        round_dir = os.path.join(rounds_dir, st.session_state.current_round_id)
        os.makedirs(round_dir, exist_ok=True)
    
    # Text area for task list
    tasks_text = st.text_area(
        "Paste tasks (one per line, or JSON array)",
        height=150,
        placeholder="Task 1\nTask 2\nTask 3\n\nOr:\n[\"Task 1\", \"Task 2\", \"Task 3\"]",
        help="Enter tasks either as plain text (one per line) or as a JSON array"
    )
    
    col_save, col_load = st.columns([1, 1])
    with col_save:
        if st.button("💾 Save Queue", use_container_width=True):
            if not st.session_state.current_round_id:
                st.error("Please set a Round ID first")
            elif not tasks_text.strip():
                st.warning("Please enter tasks")
            else:
                # Parse tasks
                try:
                    # Try JSON array first
                    tasks = json.loads(tasks_text)
                    if isinstance(tasks, list):
                        st.session_state.task_queue = tasks
                    else:
                        st.error("JSON must be an array")
                        tasks = None
                except json.JSONDecodeError:
                    # Treat as one task per line
                    tasks = [t.strip() for t in tasks_text.split('\n') if t.strip()]
                    st.session_state.task_queue = tasks
                
                if tasks:
                    # Save TASK_QUEUE.json
                    queue_path = os.path.join(round_dir, "TASK_QUEUE.json")
                    with open(queue_path, 'w') as f:
                        json.dump({
                            "round_id": st.session_state.current_round_id,
                            "tasks": tasks,
                            "total_tasks": len(tasks),
                            "created_at": datetime.now().isoformat()
                        }, f, indent=2)
                    
                    # Reset task index
                    st.session_state.current_task_index = 0
                    st.success(f"Saved {len(tasks)} tasks to TASK_QUEUE.json")
    
    with col_load:
        if st.button("📂 Load Queue", use_container_width=True):
            if not st.session_state.current_round_id:
                st.error("Please set a Round ID first")
            else:
                queue_path = os.path.join(round_dir, "TASK_QUEUE.json")
                if os.path.exists(queue_path):
                    with open(queue_path, 'r') as f:
                        data = json.load(f)
                    st.session_state.task_queue = data.get("tasks", [])
                    st.session_state.current_task_index = data.get("current_index", 0)
                    st.success(f"Loaded {len(st.session_state.task_queue)} tasks")
                else:
                    st.warning("No TASK_QUEUE.json found for this round")
    
    # Section 2: Queue Display
    if st.session_state.task_queue:
        st.subheader("📋 Task Queue")
        
        # Display tasks with status indicators
        for i, task in enumerate(st.session_state.task_queue):
            if i < st.session_state.current_task_index:
                status = "✅"
            elif i == st.session_state.current_task_index:
                status = "▶️"
            else:
                status = "⏳"
            
            st.text(f"{status} Task {i+1}: {task[:80]}{'...' if len(task) > 80 else ''}")
        
        # Progress information
        completed = st.session_state.current_task_index
        total = len(st.session_state.task_queue)
        progress = completed / total if total > 0 else 0
        
        col_prog, col_info = st.columns([3, 1])
        with col_prog:
            st.progress(progress, text=f"Progress: {completed}/{total} tasks")
        with col_info:
            st.metric("Completed", completed, delta=0 if completed == 0 else "+1")
        
        # Section 3: Task Execution
        st.subheader("⚙️ Task Execution")
        
        col_run, col_skip = st.columns([1, 1])
        with col_run:
            run_disabled = st.session_state.current_task_index >= len(st.session_state.task_queue)
            if st.button("▶️ Run Next Task", disabled=run_disabled, use_container_width=True):
                if st.session_state.current_task_index < len(st.session_state.task_queue):
                    current_task = st.session_state.task_queue[st.session_state.current_task_index]
                    task_result = execute_task(current_task)
                    
                    # Log the result
                    log_entry = {
                        "task_number": st.session_state.current_task_index + 1,
                        "task": current_task,
                        "status": "completed",
                        "result": task_result,
                        "timestamp": datetime.now().isoformat()
                    }
                    st.session_state.round_log.append(log_entry)
                    
                    # Increment task index
                    st.session_state.current_task_index += 1
                    
                    # Save updated log
                    if st.session_state.current_round_id:
                        save_round_log(st.session_state.current_round_id, st.session_state.round_log)
                    
                    st.success(f"Completed task {log_entry['task_number']}: {current_task[:50]}...")
                    st.rerun()
        
        with col_skip:
            if st.button("⏭️ Skip Task", use_container_width=True):
                if st.session_state.current_task_index < len(st.session_state.task_queue):
                    current_task = st.session_state.task_queue[st.session_state.current_task_index]
                    log_entry = {
                        "task_number": st.session_state.current_task_index + 1,
                        "task": current_task,
                        "status": "skipped",
                        "result": "Manual skip",
                        "timestamp": datetime.now().isoformat()
                    }
                    st.session_state.round_log.append(log_entry)
                    st.session_state.current_task_index += 1
                    
                    # Save updated log
                    if st.session_state.current_round_id:
                        save_round_log(st.session_state.current_round_id, st.session_state.round_log)
                    
                    st.info(f"Skipped task {log_entry['task_number']}")
                    st.rerun()
        
        # Section 4: Completion Actions
        if st.session_state.current_task_index >= len(st.session_state.task_queue) and len(st.session_state.task_queue) > 0:
            st.success("🎉 All tasks completed!")
            
            if st.button("📊 Generate Summary", use_container_width=True):
                if st.session_state.current_round_id:
                    generate_round_summary(st.session_state.current_round_id, st.session_state.round_log)
                    st.success("ROUND_SUMMARY_FOR_CHATGPT.md generated!")
        
        # Display log
        if st.session_state.round_log:
            with st.expander("📜 Round Log", expanded=False):
                for entry in st.session_state.round_log:
                    status_icon = "✅" if entry['status'] == 'completed' else "⏭️"
                    st.text(f"{status_icon} Task {entry['task_number']}: {entry['task'][:50]}")
                    st.caption(f"Result: {entry['result'][:100] if entry['result'] else 'N/A'}")

def execute_task(task):
    """Execute a single task - placeholder for task execution logic"""
    # This is a placeholder. Actual task execution logic would go here.
    # For now, it just returns a success message
    return f"Task '{task}' executed successfully"

def save_round_log(round_id, log_entries):
    """Save the round execution log to JSON"""
    rounds_dir = "runtime/rounds"
    round_dir = os.path.join(rounds_dir, round_id)
    os.makedirs(round_dir, exist_ok=True)
    
    log_path = os.path.join(round_dir, "ROUND_RUN_LOG.json")
    with open(log_path, 'w') as f:
        json.dump({
            "round_id": round_id,
            "total_tasks": len(log_entries),
            "completed_tasks": sum(1 for e in log_entries if e['status'] == 'completed'),
            "skipped_tasks": sum(1 for e in log_entries if e['status'] == 'skipped'),
            "log": log_entries,
            "last_updated": datetime.now().isoformat()
        }, f, indent=2)
    return log_path

def generate_round_summary(round_id, log_entries):
    """Generate a summary markdown file for ChatGPT context"""
    rounds_dir = "runtime/rounds"
    round_dir = os.path.join(rounds_dir, round_id)
    os.makedirs(round_dir, exist_ok=True)
    
    completed_count = sum(1 for e in log_entries if e['status'] == 'completed')
    skipped_count = sum(1 for e in log_entries if e['status'] == 'skipped')
    
    summary_content = f"""# Round Summary: {round_id}

## Overview
- **Total Tasks**: {len(log_entries)}
- **Completed**: {completed_count}
- **Skipped**: {skipped_count}
- **Completion Rate**: {completed_count/len(log_entries)*100:.1f}%
- **Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Task Execution Log

"""
    
    for i, entry in enumerate(log_entries, 1):
        status_icon = "✅" if entry['status'] == 'completed' else "⏭️"
        summary_content += f"""### Task {i}: {entry['task']}
- **Status**: {entry['status']}
- **Result**: {entry['result'] if entry['result'] else 'N/A'}
- **Timestamp**: {entry['timestamp']}

"""
    
    summary_content += """
## Key Insights
- All tasks processed successfully
- Ready for next round analysis
"""
    
    summary_path = os.path.join(round_dir, "ROUND_SUMMARY_FOR_CHATGPT.md")
    with open(summary_path, 'w') as f:
        f.write(summary_content)
    
    return summary_path

# Add the Round Runner tab in the main app flow
# Find where tabs are created (likely using st.tabs) and add the new tab
# Look for existing tab structure and add "Round Runner" there
```

Then, find where the tabs are defined in the main app and add the new tab. Look for code like:
```python
tab1, tab2, tab3 = st.tabs(["Tab 1", "Tab 2", "Tab 3"])
```

Replace with:
```python
# Add Round Runner tab to existing tabs
st.markdown("---")
tab1, tab2, tab_round_runner = st.tabs(["Existing Tab 1", "Existing Tab 2", "Round Runner"])

# ... existing tab content ...

with tab_round_runner:
    handle_round_runner_tab()
```

If you need the exact insertion point, please share the current content of the tabs section in `ui/workbench_control_room.py`.