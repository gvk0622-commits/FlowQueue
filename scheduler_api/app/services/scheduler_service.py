from app.redis_client import redis_client

def get_queue_name(priority: str) -> str:
    priority = priority.upper()

    if priority == "HIGH":
        return "queue:high"
    elif priority == "LOW":
        return "queue:low"
    else:
        return "queue:normal"


def enqueue_task(task_id: str, priority: str):
    queue_name = get_queue_name(priority)
    redis_client.lpush(queue_name, task_id)
