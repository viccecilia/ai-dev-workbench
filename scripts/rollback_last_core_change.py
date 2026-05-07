import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "runtime" / "action_apply" / "CORE_CHANGE_REPORT.json"
RESULT = ROOT / "runtime" / "action_apply" / "ROLLBACK_RESULT.json"

def main():
    if not REPORT.exists():
        data = {"ok": False, "error": "CORE_CHANGE_REPORT.json not found"}
        RESULT.parent.mkdir(parents=True, exist_ok=True)
        RESULT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return

    report = json.loads(REPORT.read_text(encoding="utf-8"))
    changed_files = report.get("changed_files", [])
    backup_paths = report.get("backup_paths", [])

    restored = []
    failed = []

    for target_rel, backup_rel in zip(changed_files, backup_paths):
        target = ROOT / target_rel
        backup = ROOT / backup_rel

        if not backup.exists():
            failed.append({"target": target_rel, "backup": backup_rel, "error": "backup not found"})
            continue

        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(backup, target)
        restored.append(target_rel)

    data = {
        "ok": len(failed) == 0,
        "restored": restored,
        "failed": failed,
        "source_report": REPORT.relative_to(ROOT).as_posix(),
    }

    RESULT.parent.mkdir(parents=True, exist_ok=True)
    RESULT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(data, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()