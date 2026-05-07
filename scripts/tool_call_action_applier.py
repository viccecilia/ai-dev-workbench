import argparse
import json
import os
import re
import subprocess
import sys

def parse_actions(text):
    pattern = re.compile(
        r"<write_to_file>\s*<path>(.*?)</path>\s*<content>(.*?)</content>\s*</write_to_file>",
        re.DOTALL,
    )
    actions = []
    for m in pattern.finditer(text):
        path = m.group(1).strip()
        content = m.group(2).strip()

        if content.startswith("<![CDATA[") and content.endswith("]]>"):
            content = content[len("<![CDATA["):-len("]]>")].strip()

        actions.append({"path": path, "content": content})

    return actions

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True)
    args = parser.parse_args()

    with open(args.source, "r", encoding="utf-8") as f:
        text = f.read()

    actions = parse_actions(text)
    os.makedirs("runtime/action_apply", exist_ok=True)

    written = []
    failed = []
    verified_writes = []
    verification_failed = []

    for a in actions:
        target = a["path"]

        cmd = [
            sys.executable,
            "scripts/local_action_runner.py",
            "write_file",
            target,
            a["content"],
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)

        print(result.stdout)
        if result.stderr:
            print(f"[STDERR] {result.stderr}")

        # ✅ 关键：独立验证
        if result.returncode == 0 and os.path.exists(target) and os.path.getsize(target) > 0:
            written.append(target)
            verified_writes.append(target)
            print(f"[VERIFY OK] {target}")
        else:
            failed.append({
                "path": target,
                "stderr": result.stderr,
                "stdout": result.stdout,
            })
            verification_failed.append(target)
            print(f"[VERIFY FAIL] {target}")

    report = {
        "source": args.source,
        "detected_actions": len(actions),
        "applied_actions": len(written),
        "failed_actions": len(failed),
        "written_files": written,
        "verified_writes": verified_writes,
        "verification_failed": verification_failed,
        "failed": failed,
    }

    task_dir = os.path.dirname(args.source)
    output_path = os.path.join(task_dir, "ACTION_APPLY_RESULT.json")

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
        print(f"[REPORT SAVED] {output_path}")

    print(json.dumps(report, ensure_ascii=False, indent=2))

    if failed or not actions:
        sys.exit(1)

if __name__ == "__main__":
    main()