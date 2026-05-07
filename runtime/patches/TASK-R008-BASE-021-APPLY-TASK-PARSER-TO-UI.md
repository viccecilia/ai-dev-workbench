# APPLY TASK PARSER TO UI

## Target File
ui/workbench_control_room.py

## Patch Plan

### 1. Add parser function

def parse_round_task(text: str):
    import re
    current_task_section = text.split("# CURRENT TASK")[-1] if "# CURRENT TASK" in text else text
    task_match = re.search(r"\b(TASK-R\d{3}(?:-[A-Z0-9]+)+)\b", current_task_section)
    task = task_match.group(1) if task_match else ""
    round_match = re.search(r"\bR\d{3}\b", task or current_task_section)
    round_id = round_match.group(0) if round_match else ""
    return {"round": round_id, "task": task}

---

### 2. Insert BEFORE widget creation

parsed = parse_round_task(prompt_text)

if "round_id" not in st.session_state:
    st.session_state.round_id = parsed["round"]

if "current_task" not in st.session_state:
    st.session_state.current_task = parsed["task"]

---

### 3. Add overwrite button

has_existing = bool(st.session_state.round_id or st.session_state.current_task)

if has_existing and parsed["task"]:
    if st.button("Overwrite with detected TASK"):
        st.session_state.round_id = parsed["round"]
        st.session_state.current_task = parsed["task"]

---

## Important

- Do NOT modify session_state AFTER widget creation
- Must be BEFORE input widgets
- Keep all existing UI intact

## Expected Result

Input:
TASK-R008-BASE-021-APPLY-TASK-PARSER-TO-UI

Output:
round = R008
task = full TASK ID