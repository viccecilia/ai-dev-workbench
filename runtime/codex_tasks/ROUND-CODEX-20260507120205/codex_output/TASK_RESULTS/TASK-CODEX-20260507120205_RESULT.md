## What Changed

Implemented a new static HTML landing-page sample for domestic charter travel v4.

## Modified Files

- `sandbox_projects/china_charter_landing_v4/index.html`
- `sandbox_projects/china_charter_landing_v4/styles.css`
- `sandbox_projects/china_charter_landing_v4/README.md`

## Verification Command

```powershell
$html = Get-Content -Raw -Path 'sandbox_projects\china_charter_landing_v4\index.html'; @('index.html','styles.css','README.md') | ForEach-Object { if (-not (Test-Path "sandbox_projects\china_charter_landing_v4\$_")) { throw "Missing $_" } }; if ($html -notmatch 'GOAL-UI-20260507120205') { throw 'Missing goal marker' }; 'verification_passed'
```

## Verification Result

Passed with output:

```text
verification_passed
```

Additional scope check returned no newer files under `ui/`, `tests/`, or `scripts/`.

## Risks / Unfinished

Workbench Gate must still decide acceptance. Codex did not approve its own result.

The page references a remote hero image, which may not display if opened without network access.

## Next Recommendation

Let Workbench collect the `codex_output/` package and run Gate for `ROUND-CODEX-20260507120205`.
