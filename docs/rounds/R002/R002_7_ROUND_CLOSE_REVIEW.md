# R002-7 Round Close Review

目标：

封盘 R002

自动完成：

- capability review update
- capability delta generation
- next round recommendation
- round close summary

运行：

```powershell
python -m scripts.r002_round_close_review_service --round R002
```

输出：

```text
memory/capability/R002_CAPABILITY_REVIEW.md
memory/capability/R003_NEXT_ROUND_RECOMMENDATION.md
runtime/round_close/R002/
```
