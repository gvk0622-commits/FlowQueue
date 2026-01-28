from fastapi import APIRouter, HTTPException
from datetime import datetime
from bson import ObjectId
from app.models.task_model import TaskCreate
from app.database import task_collection
from app.redis_client import redis_client

router = APIRouter(prefix="/tasks", tags=["Tasks"])


# ---------------- CREATE TASK ----------------
@router.post("/")
def create_task(task: TaskCreate):
    new_task = {
        "name": task.name,
        "priority": task.priority,
        "payload": task.payload,
        "status": "QUEUED",
        "retry_count": 0,
        "max_retries": task.max_retries,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }

    result = task_collection.insert_one(new_task)
    task_id = str(result.inserted_id)

    queue_name = f"queue:{task.priority.lower()}"
    redis_client.rpush(queue_name, task_id)

    print(f"📤 Task {task_id} pushed to {queue_name}", flush=True)

    return {
        "task_id": task_id,
        "status": "QUEUED"
    }


# ---------------- GET TASK STATUS ----------------
@router.get("/{task_id}")
def get_task_status(task_id: str):
    try:
        task = task_collection.find_one({"_id": ObjectId(task_id)})
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid task ID")

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    return {
        "task_id": task_id,
        "name": task["name"],
        "priority": task["priority"],
        "status": task["status"],
        "retry_count": task["retry_count"],
        "max_retries": task["max_retries"],
        "updated_at": task["updated_at"]
    }
