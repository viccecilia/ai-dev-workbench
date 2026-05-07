# scripts/capability_review_service.py
# R001-5 Capability Review Layer
#
# Purpose:
#   Review what capabilities were added in the current round, classify them as
#   trunk / branch / leaf, generate human-readable capability maps, and recommend
#   the next round.
#
# Usage:
#   python -m scripts.capability_review_service --round R001
#
# Expected inputs:
#   memory/skills/index/skill_registry.json        optional
#   memory/skills/index/skill_tree.md              optional
#   worktrees/**/result.json                       optional
#   runtime/**/selected_skills.json                optional
#
# Outputs:
#   memory/capability/SYSTEM_CAPABILITY_MAP.md
#   memory/capability/NEXT_ROUND_RECOMMENDATION.md
#   memory/capability/capability_review_R001.json

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


ROOT = Path(__file__).resolve().parents[1]
MEMORY_DIR = ROOT / "memory"
CAPABILITY_DIR = MEMORY_DIR / "capability"
SKILL_INDEX_DIR = MEMORY_DIR / "skills" / "index"


@dataclass
class CapabilityItem:
    name: str
    level: str              # trunk | branch | leaf
    source: str
    description: str
    evidence: List[str]
    next_action: str


@dataclass
class CapabilityReview:
    round_code: str
    generated_at: str
    summary: str
    capabilities: List[CapabilityItem]
    next_round: Dict[str, Any]


def _read_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def _safe_read(path: Path) -> str:
    if not path.exists():
        return ""
    try:
        return path.read_text(encoding="utf-8")
    except Exception:
        return ""


def _collect_result_jsons(root: Path) -> List[Path]:
    candidates: List[Path] = []
    for folder in ["worktrees", "runtime", "memory", "results"]:
        p = root / folder
        if p.exists():
            candidates.extend(p.rglob("result.json"))
    return sorted(set(candidates))


def _collect_selected_skill_jsons(root: Path) -> List[Path]:
    candidates: List[Path] = []
    for folder in ["runtime", "memory", "worktrees"]:
        p = root / folder
        if p.exists():
            candidates.extend(p.rglob("selected_skills.json"))
    return sorted(set(candidates))


def load_skill_registry() -> List[Dict[str, Any]]:
    raw = _read_json(SKILL_INDEX_DIR / "skill_registry.json", [])
    if isinstance(raw, dict):
        if isinstance(raw.get("skills"), list):
            return raw["skills"]
        return list(raw.values())
    if isinstance(raw, list):
        return raw
    return []


def classify_skill(path_or_name: str) -> str:
    text = (path_or_name or "").strip()
    if not text:
        return "leaf"
    parts = [p for p in text.replace("\\", "/").split("/") if p]
    if len(parts) <= 1:
        return "trunk"
    if len(parts) == 2:
        return "leaf"
    return "branch"


def infer_capabilities_from_registry(registry: List[Dict[str, Any]]) -> List[CapabilityItem]:
    items: List[CapabilityItem] = []

    trunks = set()
    for s in registry:
        path = str(s.get("skill_tree_path") or s.get("path") or s.get("name") or "")
        if "/" in path:
            trunks.add(path.split("/")[0])
        elif path:
            trunks.add(path)

    for trunk in sorted(trunks):
        items.append(
            CapabilityItem(
                name=trunk,
                level="trunk",
                source="skill_registry",
                description=f"Core capability domain: {trunk}",
                evidence=["memory/skills/index/skill_registry.json"],
                next_action="Keep as capability trunk; expand only through reviewed branch/leaf skills.",
            )
        )

    for s in registry:
        path = str(s.get("skill_tree_path") or s.get("path") or s.get("name") or "")
        if not path or "/" not in path:
            continue
        items.append(
            CapabilityItem(
                name=path,
                level=classify_skill(path),
                source=str(s.get("source_agent") or s.get("source") or "skill_registry"),
                description=str(s.get("description") or s.get("summary") or f"Operational skill: {path}"),
                evidence=["memory/skills/index/skill_registry.json"],
                next_action="Use as selectable/injectable execution capability; review after real task usage.",
            )
        )

    return items


def infer_runtime_capabilities(root: Path) -> List[CapabilityItem]:
    items: List[CapabilityItem] = []

    result_files = _collect_result_jsons(root)
    selected_skill_files = _collect_selected_skill_jsons(root)

    if selected_skill_files:
        items.append(
            CapabilityItem(
                name="runtime/skill_selection_and_context_injection",
                level="branch",
                source="runtime",
                description="Runtime can select relevant skills for a task and inject them into Codex context.",
                evidence=[str(p.relative_to(root)) for p in selected_skill_files[:10]],
                next_action="Measure whether selected skills improved execution quality and record deviations.",
            )
        )

    if result_files:
        items.append(
            CapabilityItem(
                name="verification/result_feedback_loop",
                level="branch",
                source="verification",
                description="Execution results can be collected from result.json and used as review evidence.",
                evidence=[str(p.relative_to(root)) for p in result_files[:10]],
                next_action="Use result.json as input to capability review and next-round planning.",
            )
        )

    return items


def dedupe_capabilities(items: List[CapabilityItem]) -> List[CapabilityItem]:
    seen = set()
    out: List[CapabilityItem] = []
    for item in items:
        key = (item.name, item.level)
        if key in seen:
            continue
        seen.add(key)
        out.append(item)
    return out


def build_review(round_code: str) -> CapabilityReview:
    registry = load_skill_registry()
    capabilities = []
    capabilities.extend(infer_capabilities_from_registry(registry))
    capabilities.extend(infer_runtime_capabilities(ROOT))
    capabilities = dedupe_capabilities(capabilities)

    if not capabilities:
        capabilities = [
            CapabilityItem(
                name="capability_review_layer",
                level="branch",
                source="R001-5",
                description="Initial capability review layer added; it can generate capability map and next-round recommendation.",
                evidence=["scripts/capability_review_service.py"],
                next_action="Run after each round and archive outputs into memory/capability.",
            )
        ]

    next_round = {
        "recommended_round": "R001-6",
        "theme": "Capability Review Integration",
        "goal": "Connect capability review outputs into autonomous_loop_service and round archive.",
        "recommended_tasks": [
            "Run capability_review_service automatically after verification.",
            "Attach SYSTEM_CAPABILITY_MAP.md to round archive.",
            "Attach NEXT_ROUND_RECOMMENDATION.md to ChatGPT handoff.",
            "Record capability deltas in JSON for long-term trend tracking.",
        ],
        "do_not_repeat": [
            "external agent import",
            "batch import",
            "skill tree build",
            "runtime skill injection",
        ],
    }

    return CapabilityReview(
        round_code=round_code,
        generated_at=datetime.now().isoformat(timespec="seconds"),
        summary=(
            "R001-5 adds a capability review layer so Workbench can understand "
            "what abilities were gained, classify them into trunk/branch/leaf, "
            "and recommend the next round."
        ),
        capabilities=capabilities,
        next_round=next_round,
    )


def render_capability_map(review: CapabilityReview) -> str:
    trunks = [c for c in review.capabilities if c.level == "trunk"]
    branches = [c for c in review.capabilities if c.level == "branch"]
    leaves = [c for c in review.capabilities if c.level == "leaf"]

    def section(title: str, rows: List[CapabilityItem]) -> str:
        if not rows:
            return f"## {title}\n\n暂无。\n"
        lines = [f"## {title}", ""]
        for c in rows:
            lines.append(f"### {c.name}")
            lines.append("")
            lines.append(f"- Source: `{c.source}`")
            lines.append(f"- Description: {c.description}")
            lines.append(f"- Evidence: {', '.join('`' + e + '`' for e in c.evidence) if c.evidence else 'none'}")
            lines.append(f"- Next action: {c.next_action}")
            lines.append("")
        return "\n".join(lines)

    return f"""# SYSTEM_CAPABILITY_MAP

Round: `{review.round_code}`
Generated: `{review.generated_at}`

---

# Summary

{review.summary}

---

{section("Trunk Capabilities", trunks)}

---

{section("Branch Capabilities", branches)}

---

{section("Leaf Capabilities", leaves)}

---

# Operating Rule

Capability Review 不替代 Verification。

Verification 判断：

```text
是否成功
```

Capability Review 判断：

```text
成功之后，系统能力增加了什么
```
"""


def render_next_round(review: CapabilityReview) -> str:
    nr = review.next_round
    tasks = "\n".join(f"- {x}" for x in nr.get("recommended_tasks", []))
    banned = "\n".join(f"- {x}" for x in nr.get("do_not_repeat", []))
    return f"""# NEXT_ROUND_RECOMMENDATION

Generated: `{review.generated_at}`
Based on round: `{review.round_code}`

---

# Recommended Next Round

```text
{nr.get("recommended_round")}
```

# Theme

```text
{nr.get("theme")}
```

# Goal

{nr.get("goal")}

---

# Recommended Tasks

{tasks}

---

# Do Not Repeat

{banned}

---

# Decision

下一轮不再扩展新的外部 agent，也不重做 skill tree。

下一轮应该把 Capability Review 接入：

```text
verification
→ capability review
→ archive
→ next round recommendation
→ ChatGPT handoff
```
"""


def write_outputs(review: CapabilityReview) -> None:
    CAPABILITY_DIR.mkdir(parents=True, exist_ok=True)

    (CAPABILITY_DIR / "SYSTEM_CAPABILITY_MAP.md").write_text(
        render_capability_map(review), encoding="utf-8"
    )
    (CAPABILITY_DIR / "NEXT_ROUND_RECOMMENDATION.md").write_text(
        render_next_round(review), encoding="utf-8"
    )
    (CAPABILITY_DIR / f"capability_review_{review.round_code}.json").write_text(
        json.dumps(
            {
                **asdict(review),
                "capabilities": [asdict(c) for c in review.capabilities],
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--round", dest="round_code", default="R001")
    args = parser.parse_args()

    review = build_review(args.round_code)
    write_outputs(review)

    print("========== CAPABILITY REVIEW COMPLETE ==========")
    print(f"[ROUND] {review.round_code}")
    print(f"[CAPABILITIES] {len(review.capabilities)}")
    print(f"[OK] {CAPABILITY_DIR / 'SYSTEM_CAPABILITY_MAP.md'}")
    print(f"[OK] {CAPABILITY_DIR / 'NEXT_ROUND_RECOMMENDATION.md'}")
    print(f"[OK] {CAPABILITY_DIR / f'capability_review_{review.round_code}.json'}")


if __name__ == "__main__":
    main()
