# NEXT_ROUND_RECOMMENDATION

Generated: `2026-04-27T10:59:40`
Based on round: `R001`

---

# Recommended Next Round

```text
R001-6
```

# Theme

```text
Capability Review Integration
```

# Goal

Connect capability review outputs into autonomous_loop_service and round archive.

---

# Recommended Tasks

- Run capability_review_service automatically after verification.
- Attach SYSTEM_CAPABILITY_MAP.md to round archive.
- Attach NEXT_ROUND_RECOMMENDATION.md to ChatGPT handoff.
- Record capability deltas in JSON for long-term trend tracking.

---

# Do Not Repeat

- external agent import
- batch import
- skill tree build
- runtime skill injection

---

# Decision

下一轮不再扩展新的外部 agent，也不重做 skill tree。

下一轮应该把 Capability Review 接入：

```text
verification
→ capability review
→ archive
→ next round recommendation
→ ChatGPT handoff
```
