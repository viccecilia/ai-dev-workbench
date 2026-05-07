import os
import json
import subprocess
from pathlib import Path

BASE_DIR = Path("runtime/execution_engine")
OUTPUT_DIR = Path("runtime/action_apply")
OUTPUT_FILE = OUTPUT_DIR / "BACKFILL_RESULT.json"


def find_api_response_files():
    targets = []
    if not BASE_DIR.exists():
        return targets

    for root, dirs, files in os.walk(BASE_DIR):
        for f in files:
            if f == "API_RESPONSE.md":
                targets.append(Path(root) / f)

    return targets


def extract_xml_block(text: str):
    import re

    # 提取 ```xml ``` 包裹内容
    match = re.search(r"```xml(.*?)```", text, re.DOTALL)
    if match:
        return match.group(1).strip()

    # 直接尝试找 action 标签
    match = re.search(r"<write_to_file>.*?</write_to_file>", text, re.DOTALL)
    if match:
        return match.group(0)

    return None


def run_applier(api_response_path: Path):
    try:
        raw = api_response_path.read_text(encoding="utf-8")

        xml = extract_xml_block(raw)

        if not xml:
            return {"success": False, "error": "NO_XML_FOUND"}

        # 临时写一个 clean 文件
        temp_path = api_response_path.parent / "_CLEANED_API_RESPONSE.xml"
        temp_path.write_text(xml, encoding="utf-8")

        result = subprocess.run(
            [
                "python",
                "scripts/tool_call_action_applier.py",
                "--source",
                str(temp_path),
            ],
            capture_output=True,
            text=True,
            timeout=60,
        )

        return {
            "success": result.returncode == 0,
            "stdout": result.stdout,
            "stderr": result.stderr,
        }

    except Exception as e:
        return {"success": False, "error": str(e)}


def parse_action_apply_result(task_dir: Path):
    result_file = task_dir / "ACTION_APPLY_RESULT.json"

    if not result_file.exists():
        return 0, 0

    try:
        data = json.loads(result_file.read_text(encoding="utf-8"))

        detected = data.get("detected_actions", 0)
        applied = data.get("applied_actions", 0)

        return detected, applied

    except Exception:
        return 0, 0


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    api_files = find_api_response_files()

    total_tasks = len(api_files)
    total_detected = 0
    total_applied = 0
    failed_tasks = []

    print(f"[BACKFILL] Found {total_tasks} API_RESPONSE.md files")

    for api_path in api_files:
        task_dir = api_path.parent
        task_name = task_dir.name

        print(f"[BACKFILL] Processing {task_name}")

        result = run_applier(api_path)

        detected, applied = parse_action_apply_result(task_dir)

        total_detected += detected
        total_applied += applied

        if not result.get("success"):
            failed_tasks.append({
                "task": task_name,
                "error": result.get("stderr") or result.get("error"),
            })

    summary = {
        "total_tasks": total_tasks,
        "total_actions_detected": total_detected,
        "total_actions_applied": total_applied,
        "failed_tasks": failed_tasks,
    }

    OUTPUT_FILE.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print("\n=== BACKFILL COMPLETE ===")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()