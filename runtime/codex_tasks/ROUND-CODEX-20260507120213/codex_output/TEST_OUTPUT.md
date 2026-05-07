# Test Output

Verification command:

```powershell
@'
from html.parser import HTMLParser
from pathlib import Path
root = Path('sandbox_projects/china_charter_landing_v4')
required = ['index.html', 'styles.css', 'README.md']
missing = [name for name in required if not (root / name).is_file()]
html = (root / 'index.html').read_text(encoding='utf-8')
assert not missing, f'missing files: {missing}'
assert 'GOAL-UI-20260507120213' in html, 'goal id missing'
class Parser(HTMLParser):
    pass
Parser().feed(html)
print('OK: required files exist')
print('OK: index.html contains GOAL-UI-20260507120213')
print('OK: index.html parsed with html.parser')
'@ | python -B -
```

Result:

```text
OK: required files exist
OK: index.html contains GOAL-UI-20260507120213
OK: index.html parsed with html.parser
```
