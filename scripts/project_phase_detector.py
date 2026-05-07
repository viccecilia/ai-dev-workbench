from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_QUEUE_PATH = ROOT / "workbench_execution_queue" / "queue.json"
DEFAULT_RESULTS_ROOT = ROOT / "runtime" / "results"
DEFAULT_OUTPUT_PATH = ROOT / "runtime" / "project_state" / "CURRENT_PHASE.json"
DEFAULT_SCHEMA_PATH = ROOT / "runtime" / "project_state" / "project_phase_schema.json"


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def resolve_workspace_path(path: str | Path) -> Path:
    value = Path(path)
    return value if value.is_absolute() else ROOT / value


def read_json(path: str | Path, default: Any | None = None) -> Any:
    target = resolve_workspace_path(path)
    if not target.exists():
        return {} if default is None else default
    try:
        return json.loads(target.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {} if default is None else default


def write_json(path: str | Path, data: dict[str, Any]) -> None:
    target = resolve_workspace_path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def round_id_of(round_item: dict[str, Any]) -> str:
    return str(round_item.get("round_id") or round_item.get("id") or round_item.get("name") or "")


def status_of(round_item: dict[str, Any]) -> str:
    return str(round_item.get("status") or "").lower()


def load_round_summaries(results_root: str | Path) -> dict[str, str]:
    root = resolve_workspace_path(results_root)
    summaries: dict[str, str] = {}
    if not root.exists():
        return summaries
    for summary_path in root.glob("ROUND-*/ROUND_SUMMARY.md"):
        summaries[summary_path.parent.name] = summary_path.read_text(encoding="utf-8", errors="replace")
    return summaries


def count_status(rounds: list[dict[str, Any]], status: str) -> int:
    return sum(1 for item in rounds if status_of(item) == status)


def detect_phase_from_state(queue: dict[str, Any], round_summaries: dict[str, str]) -> dict[str, Any]:
    rounds = queue.get("rounds") if isinstance(queue.get("rounds"), list) else []
    accepted_count = count_status(rounds, "accepted") + count_status(rounds, "completed")
    failed_count = count_status(rounds, "failed")
    blocked_count = count_status(rounds, "blocked")
    ready_count = count_status(rounds, "ready")
    running_count = count_status(rounds, "running")
    executed_summary_count = len(round_summaries)

    if not rounds:
        phase = "blueprint"
        confidence = "high"
        reason = "no rounds exist yet; project is still defining direction and contracts"
    elif failed_count > 0:
        phase = "refinement"
        confidence = "high"
        reason = "one or more rounds failed; next work should refine or repair behavior"
    elif accepted_count >= 5 and executed_summary_count >= 3:
        phase = "stabilization"
        confidence = "high"
        reason = "multiple rounds executed successfully with stable archived summaries"
    elif accepted_count > 0:
        phase = "execution"
        confidence = "high"
        reason = "at least one round has been accepted by the gate"
    elif ready_count > 0 or blocked_count > 0 or running_count > 0:
        phase = "structure"
        confidence = "medium"
        reason = "round structures exist but no accepted execution evidence is present"
    else:
        phase = "blueprint"
        confidence = "medium"
        reason = "queue exists but no executable round state was detected"

    return {
        "phase": phase,
        "confidence": confidence,
        "reason": reason,
        "signals": {
            "rounds_count": len(rounds),
            "accepted_count": accepted_count,
            "failed_count": failed_count,
            "blocked_count": blocked_count,
            "ready_count": ready_count,
            "running_count": running_count,
            "round_summaries_count": executed_summary_count,
        },
    }


def detect_project_phase(
    queue_path: str | Path = DEFAULT_QUEUE_PATH,
    results_root: str | Path = DEFAULT_RESULTS_ROOT,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
    schema_path: str | Path = DEFAULT_SCHEMA_PATH,
) -> dict[str, Any]:
    queue = read_json(queue_path, default={"rounds": []})
    if not isinstance(queue, dict):
        queue = {"rounds": []}
    round_summaries = load_round_summaries(results_root)
    detected = detect_phase_from_state(queue, round_summaries)
    schema = read_json(schema_path, default={})
    phases = schema.get("phases") if isinstance(schema, dict) else {}
    detected["phase_defined"] = detected["phase"] in phases if isinstance(phases, dict) else False
    detected["detected_at"] = now()
    detected["source_paths"] = {
        "queue": str(resolve_workspace_path(queue_path)),
        "results": str(resolve_workspace_path(results_root)),
        "schema": str(resolve_workspace_path(schema_path)),
    }
    write_json(output_path, detected)
    return detected


def main() -> None:
    parser = argparse.ArgumentParser(description="Detect the current Workbench project phase.")
    parser.add_argument("--queue-path", default=str(DEFAULT_QUEUE_PATH))
    parser.add_argument("--results-root", default=str(DEFAULT_RESULTS_ROOT))
    parser.add_argument("--output-path", default=str(DEFAULT_OUTPUT_PATH))
    parser.add_argument("--schema-path", default=str(DEFAULT_SCHEMA_PATH))
    args = parser.parse_args()

    result = detect_project_phase(
        queue_path=args.queue_path,
        results_root=args.results_root,
        output_path=args.output_path,
        schema_path=args.schema_path,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
