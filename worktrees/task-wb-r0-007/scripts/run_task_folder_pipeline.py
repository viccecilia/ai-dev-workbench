from scripts.task_queue_service import enqueue_round_tasks
from scripts.dashboard_state_service import get_dashboard_summary


def main():
    round_code = "R000"
    count = enqueue_round_tasks(round_code)
    print(f"[OK] 已为 {round_code} 入队 {count} 个任务")

    summary = get_dashboard_summary()
    print("[Dashboard Summary]")
    for k, v in summary.items():
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()