# SYSTEM_CAPABILITY_MAP

Round: `R001`
Status: seed file for R001-5

---

# Current System Capability Layers

```text
Human
↓
ChatGPT strategy
↓
Workbench scheduling / memory / skill routing
↓
Codex execution
↓
Verification judgment
↓
Lessons / Archive long-term memory
```

---

# Trunk Capabilities

## architecture

系统架构判断能力。

## planning

任务拆解、下一轮规划能力。

## execution

代码执行与补丁落地能力。

## debugging

错误定位与修复能力。

## verification

独立验收与结果判断能力。

## context

上下文打包、检索、注入能力。

## memory

经验沉淀、长期复用能力。

## review

代码与系统能力复盘能力。

---

# Branch Capabilities

## external_agent_memory

吸收外部 agent 的经验，但不直接放权。

## skill_tree_system

把 skills 从文件堆升级为可索引、可匹配、可注入的能力树。

## runtime_skill_selection

根据 task 自动匹配 skills。

## context_injection

把 selected skills 注入 CODEX_CONTEXT。

## capability_review_layer

本轮新增。用于识别系统新增能力、分类能力层级，并给出下一轮建议。

---

# Leaf Capabilities

## architecture/system_design

系统设计能力。

## planning/task_decomposition

任务拆解能力。

## execution/safe_patch

安全补丁能力。

## execution/minimal_patch

最小修改能力。

## debugging/traceback_repair

Traceback 修复能力。

## verification/test_feedback_loop

测试反馈闭环能力。

## context/context_pack

上下文打包能力。

## context/retrieval

上下文检索能力。

## memory/lesson_memory

经验沉淀能力。

## review/code_review

代码审查能力。

---

# Review Rule

Verification 判断是否成功。

Capability Review 判断系统因此增加了什么能力。
