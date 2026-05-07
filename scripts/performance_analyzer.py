from __future__ import annotations

import argparse
import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RESULTS_ROOT = ROOT / "runtime" / "results"
DEFAULT_PROGRESS_PATH = ROOT / "runtime" / "project_state" / "PROJECT_PROGRESS.json"
DEFAULT_QUEUE_PATH = ROOT / "workbench_execution_queue" / "queue.json"
DEFAULT_OUTPUT_PATH = ROOT / "runtime" / "project_state" / "PERFORMANCE_REPORT.json"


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
        return json.loads(target.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError:
        return {} if default is None else default


def write_json(path: str | Path, data: dict[str, Any]) -> None:
    target = resolve_workspace_path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def normalize_path(value: str) -> str:
    return value.replace("\\", "/").strip()


def round_sort_key(path: Path) -> tuple[int, str]:
    suffix = path.name.rsplit("-", 1)[-1]
    return (int(suffix) if suffix.isdigit() else -1, path.name)


def load_action_package(round_id: str, queue_item: dict[str, Any], queue_path: str | Path) -> dict[str, Any]:
    explicit_path = queue_item.get("path")
    if explicit_path:
        candidate = resolve_workspace_path(Path(str(explicit_path)) / "ACTION_PACKAGE.json")
        if candidate.exists():
            return read_json(candidate, default={})

    queue_root = resolve_workspace_path(queue_path).parent
    candidate = queue_root / round_id / "ACTION_PACKAGE.json"
    if candidate.exists():
        return read_json(candidate, default={})
    return {}


def load_queue_index(queue_path: str | Path) -> dict[str, dict[str, Any]]:
    queue = read_json(queue_path, default={"rounds": []})
    rounds = queue.get("rounds") if isinstance(queue, dict) else []
    index: dict[str, dict[str, Any]] = {}
    if not isinstance(rounds, list):
        return index
    for item in rounds:
        if not isinstance(item, dict):
            continue
        round_id = str(item.get("round_id") or item.get("id") or "")
        if round_id:
            index[round_id] = item
    return index


def load_round_records(results_root: str | Path, queue_path: str | Path) -> list[dict[str, Any]]:
    root = resolve_workspace_path(results_root)
    queue_index = load_queue_index(queue_path)
    records: list[dict[str, Any]] = []
    if not root.exists():
        return records

    for result_path in sorted(root.glob("ROUND-*/RESULT.json"), key=lambda item: round_sort_key(item.parent)):
        result = read_json(result_path, default={})
        if not isinstance(result, dict):
            continue
        round_id = str(result.get("round_id") or result_path.parent.name)
        queue_item = queue_index.get(round_id, {})
        action_package = load_action_package(round_id, queue_item, queue_path)
        actions = action_package.get("actions") if isinstance(action_package, dict) else []
        if not isinstance(actions, list):
            actions = []
        files_changed = [
            normalize_path(str(path))
            for path in result.get("files_changed", [])
            if str(path).strip()
        ]
        action_types = [
            str(action.get("action_type"))
            for action in actions
            if isinstance(action, dict) and action.get("action_type")
        ]
        targets = [
            normalize_path(str(action.get("target_path") or action.get("source_path") or ""))
            for action in actions
            if isinstance(action, dict) and (action.get("target_path") or action.get("source_path"))
        ]
        records.append(
            {
                "round_id": round_id,
                "task_id": str(result.get("task_id") or queue_item.get("task_id") or ""),
                "status": str(result.get("status") or queue_item.get("status") or ""),
                "declared_completion": bool(result.get("declared_completion")),
                "files_changed": files_changed,
                "tests_run": result.get("tests_run", []),
                "known_risks": result.get("known_risks", []),
                "action_types": action_types,
                "action_targets": targets,
                "actions_count": len(actions),
                "result_path": str(result_path),
            }
        )
    return records


def action_signature(record: dict[str, Any]) -> str:
    action_types = ",".join(sorted(record.get("action_types", [])))
    targets = ",".join(sorted(record.get("action_targets", []) or record.get("files_changed", [])))
    files = ",".join(sorted(record.get("files_changed", [])))
    return f"actions={action_types}|targets={targets}|files={files}"


def find_repeated_rounds(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for record in records:
        signature = action_signature(record)
        if signature.strip("|") and signature != "actions=|targets=|files=":
            grouped[signature].append(record)

    repeated: list[dict[str, Any]] = []
    for signature, items in grouped.items():
        if len(items) < 2:
            continue
        repeated.append(
            {
                "signature": signature,
                "round_ids": [item["round_id"] for item in items],
                "count": len(items),
                "files_changed": sorted({path for item in items for path in item.get("files_changed", [])}),
                "action_types": sorted({action for item in items for action in item.get("action_types", [])}),
            }
        )
    return sorted(repeated, key=lambda item: (-item["count"], item["signature"]))


def find_low_value_rounds(records: list[dict[str, Any]], repeated_groups: list[dict[str, Any]]) -> list[dict[str, Any]]:
    repeated_round_ids = {
        round_id
        for group in repeated_groups
        for round_id in group.get("round_ids", [])[1:]
    }
    low_value: list[dict[str, Any]] = []
    for record in records:
        reasons: list[str] = []
        if not record.get("declared_completion"):
            reasons.append("declared_completion is false")
        if not record.get("files_changed"):
            reasons.append("no files_changed recorded")
        if str(record.get("status")).lower() in {"failed", "blocked", "missing_result"}:
            reasons.append(f"status is {record.get('status')}")
        if record["round_id"] in repeated_round_ids:
            reasons.append("repeated action signature after an earlier round")
        if reasons:
            low_value.append(
                {
                    "round_id": record["round_id"],
                    "task_id": record.get("task_id", ""),
                    "reasons": reasons,
                    "files_changed": record.get("files_changed", []),
                }
            )
    return low_value


def efficiency_metrics(
    records: list[dict[str, Any]],
    repeated_groups: list[dict[str, Any]],
    low_value_rounds: list[dict[str, Any]],
    progress: dict[str, Any],
) -> dict[str, Any]:
    total = len(records)
    unique_files = {path for record in records for path in record.get("files_changed", [])}
    repeated_round_ids = {
        round_id
        for group in repeated_groups
        for round_id in group.get("round_ids", [])[1:]
    }
    accepted = int(progress.get("accepted_rounds") or sum(1 for item in records if item.get("declared_completion")))
    total_project_rounds = int(progress.get("total_rounds") or total)
    return {
        "analyzed_result_rounds": total,
        "project_total_rounds": total_project_rounds,
        "project_accepted_rounds": accepted,
        "accepted_ratio": round(accepted / total_project_rounds, 4) if total_project_rounds else 0,
        "unique_files_changed": len(unique_files),
        "average_unique_files_per_result_round": round(len(unique_files) / total, 4) if total else 0,
        "repeated_rounds_count": len(repeated_round_ids),
        "repeated_round_ratio": round(len(repeated_round_ids) / total, 4) if total else 0,
        "low_value_rounds_count": len(low_value_rounds),
        "low_value_round_ratio": round(len(low_value_rounds) / total, 4) if total else 0,
    }


def recommendations(metrics: dict[str, Any], repeated_groups: list[dict[str, Any]], low_value_rounds: list[dict[str, Any]]) -> list[str]:
    output: list[str] = []
    if repeated_groups:
        output.append("Prefer refinement or consolidation before generating another round with the same action signature.")
    if metrics.get("repeated_round_ratio", 0) >= 0.25:
        output.append("Reduce repeated polish loops; require a distinct target or explicit value note for the next auto goal.")
    if low_value_rounds:
        output.append("Review low-value rounds before expanding the queue.")
    if not output:
        output.append("Execution efficiency looks healthy; continue bounded blueprint-driven rounds.")
    return output


def analyze_performance(
    results_root: str | Path = DEFAULT_RESULTS_ROOT,
    progress_path: str | Path = DEFAULT_PROGRESS_PATH,
    queue_path: str | Path = DEFAULT_QUEUE_PATH,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
) -> dict[str, Any]:
    progress = read_json(progress_path, default={})
    records = load_round_records(results_root, queue_path)
    repeated = find_repeated_rounds(records)
    low_value = find_low_value_rounds(records, repeated)
    metrics = efficiency_metrics(records, repeated, low_value, progress if isinstance(progress, dict) else {})
    report = {
        "status": "performance_report_generated",
        "generated_at": now(),
        "summary": {
            "repeated_rounds_detected": bool(repeated),
            "low_value_rounds_detected": bool(low_value),
            "efficiency_needs_attention": bool(repeated or low_value),
        },
        "metrics": metrics,
        "repeated_rounds": repeated,
        "low_value_rounds": low_value,
        "recommendations": recommendations(metrics, repeated, low_value),
        "source_paths": {
            "results": str(resolve_workspace_path(results_root)),
            "project_progress": str(resolve_workspace_path(progress_path)),
            "queue": str(resolve_workspace_path(queue_path)),
        },
    }
    write_json(output_path, report)
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze Workbench round performance and repeated behavior.")
    parser.add_argument("--results-root", default=str(DEFAULT_RESULTS_ROOT))
    parser.add_argument("--progress-path", default=str(DEFAULT_PROGRESS_PATH))
    parser.add_argument("--queue-path", default=str(DEFAULT_QUEUE_PATH))
    parser.add_argument("--output-path", default=str(DEFAULT_OUTPUT_PATH))
    args = parser.parse_args()

    report = analyze_performance(
        results_root=args.results_root,
        progress_path=args.progress_path,
        queue_path=args.queue_path,
        output_path=args.output_path,
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
