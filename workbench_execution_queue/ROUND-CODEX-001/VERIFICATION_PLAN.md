# VERIFICATION PLAN

Run:

```text
python -B -m unittest tests.test_codex_task_package_builder -v
python scripts/codex_task_package_builder.py --round-id ROUND-CODEX-001
```

Then confirm:

- `runtime/codex_tasks/ROUND-CODEX-001/CODEX_TASK_BRIEF.md` exists.
- `CODEX_FORBIDDEN_SCOPE.md` contains forbidden execution areas.
- `CODEX_ACCEPTANCE.md` contains acceptance criteria.
- `CODEX_OUTPUT_CONTRACT.md` requires the standard Workbench result artifacts.
