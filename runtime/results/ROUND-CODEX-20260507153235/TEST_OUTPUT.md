## Verification Command

`$files = @('sandbox_projects\china_charter_landing_v6\index.html','sandbox_projects\china_charter_landing_v6\styles.css','sandbox_projects\china_charter_landing_v6\README.md'); foreach ($f in $files) { if (Test-Path -LiteralPath $f) { "OK exists $f" } else { "MISSING $f"; exit 1 } }; if (Select-String -LiteralPath sandbox_projects\china_charter_landing_v6\index.html -Pattern 'GOAL-UI-20260507153235' -Quiet) { 'OK goal marker present' } else { 'MISSING goal marker'; exit 1 }`

## Verification Result

Passed.

Output:

```text
OK exists sandbox_projects\china_charter_landing_v6\index.html
OK exists sandbox_projects\china_charter_landing_v6\styles.css
OK exists sandbox_projects\china_charter_landing_v6\README.md
OK goal marker present
```

## Additional Checks

Command:

`Select-String -LiteralPath sandbox_projects\china_charter_landing_v6\index.html -Pattern '三个服务卡片|三条推荐路线|两种车型说明|微信和咨询入口|FAQ 区域|10 步确认'`

Result: passed. The required page sections are present in `index.html`.
