I’ll inspect the two target files to identify the minimal required changes.
I can’t apply changes directly because the repository files were not provided in this session. Below are the exact hotfix instructions to apply only to the two allowed files.

---

## 1. Fix OpenAI unsupported `temperature`

File:

```text
scripts/execution_engine_switch.py
```

### Required change

Remove `temperature` from OpenAI request payloads.

OpenAI newer reasoning models can reject explicit `temperature`, even if set to `0`, with:

```text
Unsupported value: temperature
```

### Patch instruction

Find the OpenAI request construction in `scripts/execution_engine_switch.py`.

It will look similar to one of these patterns:

```python
client.chat.completions.create(
    model=model,
    messages=messages,
    temperature=temperature,
)
```

or:

```python
response = client.responses.create(
    model=model,
    input=prompt,
    temperature=temperature,
)
```

or:

```python
payload = {
    "model": model,
    "messages": messages,
    "temperature": temperature,
}
```

### Replace with

Do not send `temperature` for OpenAI.

Example safe fix:

```python
payload = {
    "model": model,
    "messages": messages,
}

# Do not include temperature for OpenAI.
# Some OpenAI models only support the default temperature and reject
# explicit values with: "Unsupported value: temperature".
```

If the file builds a generic kwargs dictionary used by multiple providers, apply this immediately before the OpenAI call:

```python
# OpenAI reasoning/latest models may reject explicit temperature values.
# Fall back to the model default by omitting the parameter entirely.
request_kwargs.pop("temperature", None)
```

Then call OpenAI with the sanitized kwargs:

```python
response = client.chat.completions.create(**request_kwargs)
```

or:

```python
response = client.responses.create(**request_kwargs)
```

### Important

Do not remove temperature handling for non-OpenAI providers unless the file only supports OpenAI in that path.

---

## 2. Isolate Artifact Viewer by current round/task

File:

```text
ui/workbench_control_room.py
```

## Required directory structure

When a new round starts:

```text
runtime/rounds/{round_id}/
```

When a new task runs:

```text
runtime/rounds/{round_id}/tasks/{task_id}/
```

Artifact Viewer should read only from:

```text
runtime/rounds/{current_round_id}/
```

and should no longer scan global or historical locations such as:

```text
runtime/
runtime/tasks/
runtime/artifacts/
outputs/
TASK-DVR*
```

---

## Patch instructions for `ui/workbench_control_room.py`

Add or update helpers near the top of the file:

```python
from pathlib import Path
import re
import time
```

Add these constants/helpers:

```python
RUNTIME_ROUNDS_DIR = Path("runtime") / "rounds"


def _safe_path_id(value: str) -> str:
    value = str(value or "").strip()
    value = re.sub(r"[^A-Za-z0-9_.-]+", "-", value)
    return value.strip("-") or "unknown"


def _ensure_round_dir(round_id: str) -> Path:
    round_id = _safe_path_id(round_id)
    round_dir = RUNTIME_ROUNDS_DIR / round_id
    round_dir.mkdir(parents=True, exist_ok=True)
    return round_dir


def _ensure_task_dir(round_id: str, task_id: str) -> Path:
    round_id = _safe_path_id(round_id)
    task_id = _safe_path_id(task_id)
    task_dir = RUNTIME_ROUNDS_DIR / round_id / "tasks" / task_id
    task_dir.mkdir(parents=True, exist_ok=True)
    return task_dir


def _current_round_dir():
    round_id = st.session_state.get("round_id") or st.session_state.get("current_round_id")
    if not round_id:
        return None
    return RUNTIME_ROUNDS_DIR / _safe_path_id(round_id)
```

If the file already uses `current_round_id` instead of `round_id`, keep that name consistently. The key requirement is that the active round id is stored in Streamlit session state.

---

## New round behavior

Find the code path that starts a new round.

It may look like:

```python
if st.button("Start New Round"):
    ...
```

or:

```python
def start_new_round(...):
    ...
```

Ensure it creates and stores a round id:

```python
round_id = f"round-{int(time.time())}"
st.session_state["round_id"] = round_id
st.session_state["current_round_id"] = round_id

round_dir = _ensure_round_dir(round_id)
st.session_state["round_dir"] = str(round_dir)
```

If the app already receives/generates a `round_id`, do not replace it. Just ensure:

```python
st.session_state["round_id"] = round_id
st.session_state["current_round_id"] = round_id
round_dir = _ensure_round_dir(round_id)
st.session_state["round_dir"] = str(round_dir)
```

---

## New task behavior

Find the code path that runs a task.

It may look like:

```python
if st.button("Run Task"):
    ...
```

or:

```python
def run_task(task_id, ...):
    ...
```

Before executing the task, create the task directory:

```python
round_id = st.session_state.get("round_id") or st.session_state.get("current_round_id")
if not round_id:
    round_id = f"round-{int(time.time())}"
    st.session_state["round_id"] = round_id
    st.session_state["current_round_id"] = round_id
    _ensure_round_dir(round_id)

task_id = _safe_path_id(task_id)
task_dir = _ensure_task_dir(round_id, task_id)

st.session_state["current_task_id"] = task_id
st.session_state["task_dir"] = str(task_dir)
```

If the execution engine accepts an output directory, artifact directory, working directory, or environment variable, pass this directory to it.

Examples:

```python
execution_payload["round_id"] = round_id
execution_payload["task_id"] = task_id
execution_payload["artifact_dir"] = str(task_dir)
execution_payload["output_dir"] = str(task_dir)
```

or:

```python
env["ROUND_ID"] = round_id
env["TASK_ID"] = task_id
env["ARTIFACT_DIR"] = str(task_dir)
env["OUTPUT_DIR"] = str(task_dir)
```

Do not change business logic. Only route generated artifacts into the current round/task directory.

---

## Artifact Viewer change

Find the Artifact Viewer code. It likely scans a broad directory, for example:

```python
artifact_root = Path("runtime")
```

or:

```python
artifact_root = Path("runtime/artifacts")
```

or:

```python
for path in Path(".").glob("**/*"):
```

Replace that root with the current round directory only:

```python
round_dir = _current_round_dir()

if not round_dir or not round_dir.exists():
    st.info("No artifacts for the current round yet.")
else:
    artifact_files = [
        path
        for path in round_dir.rglob("*")
        if path.is_file()
    ]

    if not artifact_files:
        st.info("No artifacts for the current round yet.")
    else:
        for path in sorted(artifact_files):
            rel_path = path.relative_to(round_dir)
            st.write(str(rel_path))
```

If the viewer currently renders files with expanders/download buttons, keep that rendering logic, but feed it only `artifact_files` from:

```python
runtime/rounds/{current_round_id}/
```

Do not include any fallback to old locations.

---

## Minimal final behavior

After the hotfix:

```text
runtime/
  rounds/
    round-001/
      tasks/
        TASK-A/
          ...
        TASK-B/
          ...
    round-002/
      tasks/
        TASK-C/
          ...
```

When `round-002` is current, Artifact Viewer must only scan:

```text
runtime/rounds/round-002/
```

It must not display:

```text
runtime/rounds/round-001/
runtime/TASK-DVR*
runtime/artifacts/
outputs/
```

---

## Validation checklist

Run these checks after patching:

1. Start a new round.
2. Confirm this exists:

```text
runtime/rounds/{round_id}/
```

3. Run a task.
4. Confirm this exists:

```text
runtime/rounds/{round_id}/tasks/{task_id}/
```

5. Confirm task output is written under that task directory.
6. Open Artifact Viewer.
7. Confirm it only shows artifacts under the active round.
8. Confirm old `TASK-DVR` artifacts are not shown.
9. Execute OpenAI path.
10. Confirm no request includes `temperature` for OpenAI.