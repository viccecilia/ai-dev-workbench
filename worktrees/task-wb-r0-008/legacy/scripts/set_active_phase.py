# -*- coding: utf-8 -*-
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.phase_switch_service import try_set_db_active_phase


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("phase_code", help="例如 ROUND-001 / PHASE-P0-PUBLISH")
    args = parser.parse_args()

    result = try_set_db_active_phase(args.phase_code)
    print("====== SET ACTIVE PHASE RESULT ======")
    print(result)


if __name__ == "__main__":
    main()
