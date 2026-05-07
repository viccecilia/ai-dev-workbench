# NEXT_ROUND_RECOMMENDATION

Based on: `R001-5 Capability Review Layer`

---

# Recommended Next Round

```text
R001-6 Capability Review Integration
```

---

# Goal

把 Capability Review 接入现有自动循环。

目标链路：

```text
task execution
→ result.json
→ verification
→ capability_review_service
→ SYSTEM_CAPABILITY_MAP
→ NEXT_ROUND_RECOMMENDATION
→ archive
→ ChatGPT handoff
```

---

# Recommended Tasks

## TASK-R001-6-001

在 autonomous loop 或 result pipeline 后追加 capability review 调用。

## TASK-R001-6-002

把 `SYSTEM_CAPABILITY_MAP.md` 自动复制进 round archive。

## TASK-R001-6-003

把 `NEXT_ROUND_RECOMMENDATION.md` 自动生成到 handoff 目录。

## TASK-R001-6-004

给 capability review 增加 delta 视角：

```text
上一轮能力
vs
本轮能力
```

---

# Do Not Do Yet

暂时不要进入 R002 Multi-Agent Layer。

R002 应该等 Capability Review 能稳定产出后再开始。
