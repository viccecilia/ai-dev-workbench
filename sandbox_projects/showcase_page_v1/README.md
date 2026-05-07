# AI Dev Workbench Showcase Page

Round: `ROUND-CODEX-20260507170223`
Goal: `GOAL-UI-20260507170223`

This folder contains a static Workbench HTML showcase page. It explains the local
round lifecycle from task submission through Codex execution, observer diff,
verification, scope scanning, Gate decision, and queue update.

## Files

- `index.html` - the openable static showcase page.
- `styles.css` - responsive page styling.
- `README.md` - task context and validation notes.

## Validation

The page can be verified with a narrow file/content check:

```powershell
Test-Path 'sandbox_projects/showcase_page_v1/index.html'
Select-String -Path 'sandbox_projects/showcase_page_v1/index.html' -Pattern 'GOAL-UI-20260507170223'
```

No backend, database, API service, or Workbench runtime module is required to
view this artifact.
