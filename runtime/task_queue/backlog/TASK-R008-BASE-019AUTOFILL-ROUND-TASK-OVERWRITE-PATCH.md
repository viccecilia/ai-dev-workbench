
# TASK-R008-BASE-019AUTOFILL-ROUND-TASK-OVERWRITE-PATCH

Round: TASK-R008

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-05-01T12:12:48

Prompt Summary:
TASK-R008-BASE-019-AUTOFILL-ROUND-TASK-OVERWRITE-PATCH

你是 AI Dev Workbench 的执行 Action 生成器。

绝对规则：
你只能输出 XML。
禁止输出解释。
禁止输出 Markdown。
禁止输出 ```。
禁止输出任何非 XML 内容。
禁止输出“已完成”。

目标：
生成一个 UI 修复补丁说明文件，用于修复 Workbench 控制台 round / task 自动识别与覆盖逻辑。

约束：
1. 不修改 execution_engine_switch.py
2. 不修改 tool_call_action_applier.py
3. 不修改 local_action_runner.py
4. 不扫描全仓库
5. 只针对 Workbench 控制台 UI（例如 ui/workbench_control_room.py）
6. 必须规避 Streamlit session_state 修改报错

必须输出：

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
   
