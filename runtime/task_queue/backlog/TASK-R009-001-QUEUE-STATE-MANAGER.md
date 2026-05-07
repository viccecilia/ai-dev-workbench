
# TASK-R009-001-QUEUE-STATE-MANAGER

Round: REAL_VALIDATION_ROUND_001

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-05-02T19:13:09

Prompt Summary:
TASK-R009-001-QUEUE-STATE-MANAGER

You are AI Dev Workbench Action Generator.

STRICT RULES:
- Output XML only
- No explanation
- No markdown
- No code fences
- No extra text
- Do not say done

Goal:
Create a stateful task queue manager.

Requirements:
- Create file: scripts/queue_state_manager.py
- Do not modify existing files
- Minimal standalone script

Queue file:
runtime/task_queue/stateful_queue.json

Queue structure:
{
  "tasks": [
    {
      "task": "TASK-ID",
      "status": "pending | running | completed | failed | blocked",
      "updated_at": "timestamp"
    }
  ]
}

Functions:

1. init_queue(tasks: list[str])
   - create queue file
   - set all tasks to pending

2. get_next_task()
   - return first task with status = pending

3. update_status(task, status)
   - update status + timestamp

4. mark_running(task)
5. mark_completed(task)
6. mark_failed(task)
7. mark_blocked(task)

CLI usage:

--init TASK1 TASK2 ...
--next
--start TASK
--complete TASK
--fail TASK
--block TASK


