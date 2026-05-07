<write_to_file>
  <path>scripts/auto_loop.py</path>
  <content><![CDATA[
from pathlib import Path
import subprocess

QUEUE_FILE = Path("runtime/task_queue.txt")

def main():
    if not QUEUE_FILE.exists():
        print("No task queue found")
        return

    tasks = [line.strip() for line in QUEUE_FILE.read_text().splitlines() if line.strip()]

    for task in tasks:
        print(f"[RUN] {task}")
        result = subprocess.run(
            ["python", "scripts/execution_engine_switch.py", "--task", task]
        )

        if result.returncode != 0:
            print(f"[STOP] Task failed: {task}")
            break

if __name__ == "__main__":
    main()
]]></content>
</write_to_file>