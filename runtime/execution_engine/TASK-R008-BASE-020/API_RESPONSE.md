<write_to_file>
  <path>scripts/blackbox_logger.py</path>
  <content><![CDATA[
from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def read_json(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def decide_status(report: dict) -> str:
    detected = int(report.get("detected_actions") or 0)
    applied = int(report.get("applied_actions") or 0)
    failed = int(report.get("failed_actions") or 0)

    if detected == 0:
        return "no_action"
    if failed > 0:
        return "action_failed"
    if applied > 0:
        return "action_applied"
    return "action_failed"


def build_log_entry(task: str, report: dict) -> dict:
    return {
        "time": now(),
        "task": task,
        "source": report.get("source", ""),
        "detected_actions": int(report.get("detected_actions") or 0),
        "applied_actions": int(report.get("applied_actions") or 0),
        "failed_actions": int(report.get("failed_actions") or 0),
        "written_files": report.get("written_files", []),
        "verified_writes": report.get("verified_writes", []),
        "verification_failed": report.get("verification_failed", []),
        "failed": report.get("failed", []),
        "status": decide_status(report),
    }


def append_blackbox_log(entry: dict) -> Path:
    log_dir = ROOT / "runtime" / "blackbox"
    log_dir.mkdir(parents=True, exist_ok=True)

    log_path = log_dir / "BLACKBOX_LOG.jsonl"

    with log_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    return log_path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", required=True)
    args = parser.parse_args()

    task = args.task
    report_path = ROOT / "runtime" / "execution_engine" / task / "ACTION_APPLY_RESULT.json"

    report = read_json(report_path)
    entry = build_log_entry(task, report)
    log_path = append_blackbox_log(entry)

    print(json.dumps({
        "ok": True,
        "task": task,
        "status": entry["status"],
        "log_path": str(log_path),
        "entry": entry,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
]]></content>
</write_to_file>