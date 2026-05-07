# R002-4 Codex Result Review Bridge

## Goal

Add a post-Codex reviewer layer:

```text
Codex result.json
→ Reviewer Agent review
→ pass / retry / archive
```

## New file

```text
scripts/codex_result_review_bridge.py
```

## Run

```powershell
python -m scripts.codex_result_review_bridge --task TASK-R002-003-DEMO --result-path runtime/results/TASK-R002-003-DEMO/result.json
```

If `--result-path` is omitted, the service checks common locations:

```text
runtime/results/<task>/result.json
runtime/codex/results/<task>/result.json
runtime/codex/<task>/result.json
worktrees/<task>/result.json
```

## Outputs

```text
runtime/codex_result_review/<task>/
├── codex_result_review.json
└── CODEX_RESULT_REVIEW.md
```

## Recommendation values

```text
archive             result is strong enough to preserve
pass_with_warning   acceptable, but missing some evidence
retry               failed execution, should go back through planning
retry_review        unclear result, needs clearer result.json
```
