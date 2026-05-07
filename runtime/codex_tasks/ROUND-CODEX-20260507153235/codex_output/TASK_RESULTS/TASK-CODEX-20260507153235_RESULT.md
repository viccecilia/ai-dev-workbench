## What Changed

Created a static Chinese-first domestic charter travel landing page v6 under `sandbox_projects/china_charter_landing_v6/`. The page includes a hero area, three service cards, three route recommendations, a 10-step consultation process, two vehicle type descriptions, a WeChat consultation entry, and an FAQ section.

## Modified Files

- `sandbox_projects/china_charter_landing_v6/index.html`
- `sandbox_projects/china_charter_landing_v6/styles.css`
- `sandbox_projects/china_charter_landing_v6/README.md`

## Verification Command

`$files = @('sandbox_projects\china_charter_landing_v6\index.html','sandbox_projects\china_charter_landing_v6\styles.css','sandbox_projects\china_charter_landing_v6\README.md'); foreach ($f in $files) { if (Test-Path -LiteralPath $f) { "OK exists $f" } else { "MISSING $f"; exit 1 } }; if (Select-String -LiteralPath sandbox_projects\china_charter_landing_v6\index.html -Pattern 'GOAL-UI-20260507153235' -Quiet) { 'OK goal marker present' } else { 'MISSING goal marker'; exit 1 }`

## Verification Result

Passed. All requested files exist and `index.html` contains `GOAL-UI-20260507153235`.

## Risks / Unfinished

No known risks.

## Next Recommendation

Proceed with Workbench Gate.
