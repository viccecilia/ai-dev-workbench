# scripts/init_external_agent_memory.py
# -*- coding: utf-8 -*-

"""
R001-002: Init External Agent Memory Folders

用途：
创建 external agent memory 文件夹结构：

memory/
    external_agents/
        inbox/
        reviewed/
        active/
        archived/

运行：
    python -m scripts.init_external_agent_memory
"""

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]

BASE_DIR = PROJECT_ROOT / "memory" / "external_agents"

FOLDERS = [
    BASE_DIR / "inbox",
    BASE_DIR / "reviewed",
    BASE_DIR / "active",
    BASE_DIR / "archived",
]


def create_folders():
    print("========== INIT EXTERNAL AGENT MEMORY ==========")

    for folder in FOLDERS:
        folder.mkdir(parents=True, exist_ok=True)
        print(f"[OK] created: {folder}")

    print("========== DONE ==========")


if __name__ == "__main__":
    create_folders()