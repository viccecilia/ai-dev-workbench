# CAPABILITY_REVIEW_REQUEST

Round: `R001-5`

---

# Purpose

本任务只新增 Capability Review Layer。

它不重复：

- External Agent Import
- Batch Agent Import
- Skill Tree
- Runtime Skill Selection
- Context Injection

---

# Goal

让 Workbench 在每轮结束后，不只知道：

```text
代码是否成功
```

还要知道：

```text
本轮新增了什么系统能力
哪些能力是树干
哪些能力是树枝
哪些能力是树叶
下一轮应该做什么
```

---

# Required New Files

```text
scripts/capability_review_service.py
memory/capability/SYSTEM_CAPABILITY_MAP.md
memory/capability/NEXT_ROUND_RECOMMENDATION.md
memory/capability/capability_review_R001.json
```

---

# Capability Classification

## Trunk

系统级主能力，例如：

- architecture
- planning
- execution
- debugging
- verification
- context
- memory
- review

## Branch

连接多个功能的中层能力，例如：

- runtime/skill_selection_and_context_injection
- verification/result_feedback_loop
- capability_review_layer

## Leaf

可被选择、注入、执行的小能力，例如：

- debugging/traceback_repair
- execution/minimal_patch
- execution/safe_patch
- verification/test_feedback_loop
- context/context_pack

---

# Acceptance Criteria

运行：

```powershell
python -m scripts.capability_review_service --round R001
```

应生成：

```text
memory/capability/SYSTEM_CAPABILITY_MAP.md
memory/capability/NEXT_ROUND_RECOMMENDATION.md
memory/capability/capability_review_R001.json
```

并输出：

```text
CAPABILITY REVIEW COMPLETE
```

---

# Expected Next Step

R001-6 不新增大模块。

R001-6 应该做：

```text
verification
→ capability review
→ archive
→ next round recommendation
→ ChatGPT handoff
```
