# scripts/r002_round_close_review_service.py

from __future__ import annotations
import json
import argparse
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parents[1]

R002_CAPABILITIES = [
    {
        "id": "R002-1",
        "name": "Planner / Executor / Reviewer Multi-Agent MVP",
        "type": "tree_branch"
    },
    {
        "id": "R002-2",
        "name": "Multi-Agent Context Injection",
        "type": "tree_leaf"
    },
    {
        "id": "R002-3",
        "name": "Round Agent Dispatch",
        "type": "tree_branch"
    },
    {
        "id": "R002-4",
        "name": "Codex Result Review Bridge",
        "type": "tree_leaf"
    },
    {
        "id": "R002-5",
        "name": "Execution Artifact Standardization",
        "type": "tree_trunk"
    },
    {
        "id": "R002-6",
        "name": "Self-Healing Retry Layer",
        "type": "tree_branch"
    }
]

R003_RECOMMENDATIONS = [
    "Real Codex execution bridge",
    "Autonomous execution loop",
    "Release governance layer",
    "Rollback safety layer",
    "Production deployment gate"
]


def now():
    return datetime.now().isoformat(timespec="seconds")


def ensure(path: Path):
    path.mkdir(parents=True, exist_ok=True)


def write_json(path: Path, data):
    ensure(path.parent)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def write_text(path: Path, text: str):
    ensure(path.parent)
    path.write_text(text, encoding="utf-8")


def update_capability_map():
    cap_dir = ROOT / "memory" / "capability"
    ensure(cap_dir)

    capability_map = {
        "updated_at": now(),
        "round": "R002",
        "new_capabilities": R002_CAPABILITIES,
        "system_stage": "AI Engineering Organization OS",
        "status": "R002_COMPLETE"
    }

    write_json(
        cap_dir / "r002_capability_delta.json",
        capability_map
    )

    md = "# R002 Capability Review\n\n"
    md += "## New Capabilities\n\n"

    for c in R002_CAPABILITIES:
        md += f"- {c['id']} | {c['name']} | {c['type']}\n"

    md += "\n## System Stage\n\n"
    md += "AI Engineering Organization OS\n"

    write_text(
        cap_dir / "R002_CAPABILITY_REVIEW.md",
        md
    )


def write_next_round():
    cap_dir = ROOT / "memory" / "capability"
    ensure(cap_dir)

    md = "# R003 Recommendation\n\n"

    for item in R003_RECOMMENDATIONS:
        md += f"- {item}\n"

    write_text(
        cap_dir / "R003_NEXT_ROUND_RECOMMENDATION.md",
        md
    )


def write_round_close():
    out_dir = ROOT / "runtime" / "round_close" / "R002"
    ensure(out_dir)

    summary = {
        "round": "R002",
        "closed_at": now(),
        "status": "COMPLETE",
        "capabilities_added": len(R002_CAPABILITIES),
        "next_round": "R003"
    }

    write_json(
        out_dir / "round_close_summary.json",
        summary
    )

    md = f"""
# R002 ROUND CLOSE

## Status

COMPLETE

## Added Capabilities

{len(R002_CAPABILITIES)}

## Next Round

R003

## Meaning

R002 completed the transformation from:

task → skill

into:

task → agents → review → retry → governance
"""

    write_text(
        out_dir / "R002_ROUND_CLOSE.md",
        md
    )

    return summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--round", default="R002")
    args = parser.parse_args()

    update_capability_map()
    write_next_round()
    summary = write_round_close()

    print("========== R002 ROUND CLOSE COMPLETE ==========")
    print(f"[ROUND] {summary['round']}")
    print(f"[STATUS] {summary['status']}")
    print(f"[CAPABILITIES_ADDED] {summary['capabilities_added']}")
    print(f"[NEXT_ROUND] {summary['next_round']}")
    print("[OK] capability review updated")
    print("[OK] next round recommendation updated")
    print("[OK] round close summary generated")


if __name__ == "__main__":
    main()
