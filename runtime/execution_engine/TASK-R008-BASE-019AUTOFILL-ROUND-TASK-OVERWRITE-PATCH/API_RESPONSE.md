<write_to_file>
  <path>runtime/patches/TASK-R008-BASE-019-AUTOFILL-ROUND-TASK-OVERWRITE.md</path>
  <content><![CDATA[
# TASK-R008-BASE-019 AUTOFILL ROUND/TASK PATCH

## 🎯 目标

修复 Workbench 控制台中 round / task 自动识别与自动填入逻辑。

---

## ❗ 当前问题

- 自动识别 round / task 不稳定
- 输入框已有值时被错误覆盖
- session_state 修改时机错误，可能触发 StreamlitAPIException

---

## ✅ 目标行为

1. 自动识别：
   - round: R008
   - task: TASK-R008-BASE-019-AUTOFILL-ROUND-TASK-OVERWRITE

2. 行为规则：
   - 输入框为空 → 自动填入
   - 输入框已有值 → 不自动覆盖

3. UI 提示：
   - 显示：已识别到新的 Round / Task
   - 提供按钮：覆盖为识别结果

4. 点击按钮后：
   - st.session_state.round_id = 识别值
   - st.session_state.current_task = 识别值

---

## ⚠️ 关键限制（必须遵守）

- 不能在 widget 创建之后修改 session_state
- 必须在 widget 渲染前处理覆盖逻辑
- 推荐使用：
  - st.session_state 初始化判断
  - 或按钮 callback 修改

---

## 🔧 修改建议（函数级）

### Step 1：解析逻辑

增加函数：

```python
def parse_round_task(text: str):
    import re
    task_match = re.search(r"(TASK-R\d+-[A-Z0-9-]+)", text)
    round_match = re.search(r"(R\d+)", text)

    return {
        "task": task_match.group(1) if task_match else None,
        "round": round_match.group(1) if round_match else None,
    }
```

### Step 2：页面加载时识别

在 `workbench_control_room.py` 顶部或初始化区域加入：

```python
# Auto-detect round/task from page context
from pathlib import Path
import re

def detect_current_round_task():
    """Scan current file or context for round/task markers."""
    here = Path(__file__).parent
    # Try to find any marker file or self-identify
    for f in here.glob("*.md"):
        text = f.read_text()
        task_m = re.search(r"(TASK-R\d+-[A-Z0-9-]+)", text)
        round_m = re.search(r"(R\d+)", text)
        if task_m and round_m:
            return round_m.group(1), task_m.group(1)
    return None, None
```

### Step 3：初始化 session_state

```python
if "round_id" not in st.session_state:
    detected_round, detected_task = detect_current_round_task()
    if detected_round:
        st.session_state.round_id = detected_round
    if detected_task:
        st.session_state.current_task = detected_task
```

### Step 4：UI 覆盖按钮（回调安全）

```python
def overwrite_round_task():
    detected_round, detected_task = detect_current_round_task()
    if detected_round:
        st.session_state.round_id = detected_round
    if detected_task:
        st.session_state.current_task = detected_task

# 只在检测到不同值时显示
detected_round, detected_task = detect_current_round_task()
if detected_round and detected_round != st.session_state.get("round_id"):
    st.info(f"已识别到新的 Round: {detected_round}")
    st.button("覆盖 Round", key="btn_overwrite_round", on_click=overwrite_round_task)

if detected_task and detected_task != st.session_state.get("current_task"):
    st.info(f"已识别到新的 Task: {detected_task}")
    st.button("覆盖 Task", key="btn_overwrite_task", on_click=overwrite_round_task)
```

---

## ✅ 验证清单

- [ ] 页面加载时自动识别 round/task
- [ ] 输入框为空时自动填入（通过 session_state 初始化）
- [ ] 输入框有值时不被覆盖
- [ ] 按钮点击后 session_state 被正确修改（通过 callback）
- [ ] 不触发 StreamlitAPIException

---

## 📌 相关文件

- `ui/workbench_control_room.py`（仅限此文件修改）

---

## 🚫 禁止修改

- `execution_engine_switch.py`
- `tool_call_action_applier.py`
- `local_action_runner.py`
- 任何引擎核心模块
  ]]></content>
</write_to_file>