
# TASK-R008-BASE-025-AUTO-LOOP

Round: REAL_VALIDATION_ROUND_001

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-05-02T13:27:19

Prompt Summary:
TASK-R008-BASE-025-AUTO-LOOP

You are AI Dev Workbench Action Generator.

STRICT RULES:
- Output XML only
- No explanation
- No markdown
- No code fences
- No extra text

Goal:
Create a simple auto loop runner for tasks.

Requirements:
- Create file: scripts/auto_loop.py
- Do not modify existing files
- Minimal implementation

Behavior:
- Read next tasks from:
  runtime/task_queue.txt

- For each line:
  run:
    python scripts/execution_engine_switch.py --task <task>

- After execution:
  continue to next

- Stop if task fails or blocked

Output:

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
       
