from __future__ import annotations

import sys
from pathlib import Path
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.workbench_db import run_query

rows = run_query("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
for r in rows:
    print(r['name'])
