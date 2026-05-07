from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PERFORMANCE_REPORT_PATH = ROOT / "runtime" / "project_state" / "PERFORMANCE_REPORT.json"
DEFAULT_OUTPUT_PATH = ROOT / "runtime" / "project_state" / "STRATEGY_OPTIMIZATION.json"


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


def primary_action(metrics: dict[str, Any], summary: dict[str, Any]) -> tuple[str, str]:
    repeated_ratio = float(metrics.get("repeated_round_ratio") or 0)
    low_value_ratio = float(metrics.get("low_value_round_ratio") or 0)
    repeated = bool(summary.get("repeated_rounds_detected"))
    low_value = bool(summary.get("low_value_rounds_detected"))

    if repeated and repeated_ratio >= 0.25:
        return "redirect_execution", "polish exhausted, require new distinct target"
    if low_value and low_value_ratio >= 0.25:
        return "require_distinct_value", "low-value rounds exceed acceptable threshold"
    if low_value:
        return "review_low_value_rounds", "low-value rounds detected"
    if repeated:
        return "avoid_repeated_action_signature", "repeated action signatures detected"
    return "continue_current_strategy", "no significant performance issue detected"


def build_policy_adjustments(action: str) -> dict[str, Any]:
    if action == "redirect_execution":
        return {
            "max_consecutive_polish_rounds": 1,
            "require_distinct_target": true_json(),
            "prefer_next_strategy": "expansion_safe",
            "new_strategy": "expansion_safe",
            "blocked_goal_actions": ["repeat_same_append_file_target"],
        }
    if action == "require_distinct_value":
        return {
            "require_distinct_target": true_json(),
            "require_value_note": true_json(),
            "prefer_next_strategy": "refinement",
        }
    if action == "review_low_value_rounds":
        return {
            "require_value_note": true_json(),
            "prefer_next_strategy": "refinement",
        }
    if action == "avoid_repeated_action_signature":
        return {
            "require_distinct_action_signature": true_json(),
            "prefer_next_strategy": "polish",
        }
    return {
        "prefer_next_strategy": "blueprint_default",
    }


def true_json() -> bool:
    return True


def optimize_strategy(
    performance_report_path: str | Path = DEFAULT_PERFORMANCE_REPORT_PATH,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
) -> dict[str, Any]:
    report = read_json(performance_report_path, default={})
    summary = report.get("summary", {}) if isinstance(report, dict) else {}
    metrics = report.get("metrics", {}) if isinstance(report, dict) else {}
    repeated_rounds = report.get("repeated_rounds", []) if isinstance(report, dict) else []
    low_value_rounds = report.get("low_value_rounds", []) if isinstance(report, dict) else []
    action, reason = primary_action(metrics if isinstance(metrics, dict) else {}, summary if isinstance(summary, dict) else {})

    optimization = {
        "status": "strategy_optimization_generated",
        "action": action,
        "new_strategy": "expansion_safe" if action == "redirect_execution" else "",
        "reason": reason,
        "policy_adjustments": build_policy_adjustments(action),
        "signals": {
            "repeated_rounds_detected": bool(summary.get("repeated_rounds_detected")) if isinstance(summary, dict) else False,
            "low_value_rounds_detected": bool(summary.get("low_value_rounds_detected")) if isinstance(summary, dict) else False,
            "repeated_round_ratio": metrics.get("repeated_round_ratio", 0) if isinstance(metrics, dict) else 0,
            "low_value_round_ratio": metrics.get("low_value_round_ratio", 0) if isinstance(metrics, dict) else 0,
            "repeated_groups_count": len(repeated_rounds) if isinstance(repeated_rounds, list) else 0,
            "low_value_rounds_count": len(low_value_rounds) if isinstance(low_value_rounds, list) else 0,
        },
        "source_paths": {
            "performance_report": str(resolve_workspace_path(performance_report_path)),
        },
        "generated_at": now(),
    }
    write_json(output_path, optimization)
    return optimization


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate STRATEGY_OPTIMIZATION.json from PERFORMANCE_REPORT.json.")
    parser.add_argument("--performance-report-path", default=str(DEFAULT_PERFORMANCE_REPORT_PATH))
    parser.add_argument("--output-path", default=str(DEFAULT_OUTPUT_PATH))
    args = parser.parse_args()

    optimization = optimize_strategy(
        performance_report_path=args.performance_report_path,
        output_path=args.output_path,
    )
    print(json.dumps(optimization, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
