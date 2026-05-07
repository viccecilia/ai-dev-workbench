# AI Dev Workbench Showcase Page v2

Round: `ROUND-CODEX-20260507182452`
Goal: `GOAL-UI-20260507182452`

This folder contains a static Workbench execution showcase page. It explains the
round lifecycle from task submission through Codex execution, codex_output
generation, intake, observer capture, verification, scope scanning, Gate
decision, and queue finalization.

## Files

- `index.html` - the openable static showcase page.
- `styles.css` - responsive page styling.
- `README.md` - task context and validation notes.

## Validation

The page can be verified with a narrow file/content check:

```powershell
Test-Path 'sandbox_projects/showcase_page_v2/index.html'
Select-String -Path 'sandbox_projects/showcase_page_v2/index.html' -Pattern 'GOAL-UI-20260507182452'
```

No backend, database, API service, Workbench runner module, Gate code, or
control-room code is required to view this artifact.
