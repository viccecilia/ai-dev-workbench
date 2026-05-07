from __future__ import annotations

import sys
from pathlib import Path
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.project_state_service import get_current_project_root
from scripts.snapshot_service import create_snapshot

root = get_current_project_root()
if not root:
    raise SystemExit('请先在控制台设置当前项目路径。')
zip_path, manifest_path = create_snapshot(root, snapshot_type='manual', note='CLI 手动快照')
print('快照完成')
print(zip_path)
print(manifest_path)
