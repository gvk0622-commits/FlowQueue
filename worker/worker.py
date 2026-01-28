import os
import time
import signal
import sys
from datetime import datetime
from pymongo import MongoClient
from bson import ObjectId
import redis

# ---------------- CONFIG ----------------
REDIS_HOST = os.getenv("REDIS_HOST", "redis")
MONGO_URL = os.getenv("MONGO_URL", "mongodb://mongodb:27017")

QUEUES = [
    "queue:high",
    "queue:medium",
    "queue:low"
]

RUNNING = True

# ---------------- SIGNAL HANDLING ----------------
def shutdown_handler(sig, frame):
    global RUNNING
    print("🛑 Worker shutting down gracefully", flush=True)
    RUNNING = False

signal.signal(signal.SIGTERM, shutdown_handler)
signal.signal(signal.SIGINT, shutdown_handler)

# ---------------- STARTUP LOGS ----------------
print("🚀 Worker started", flush=True)
print(f"🔗 Redis host: {REDIS_HOST}", flush=True)
print(f"🔗 Mongo URL: {MONGO_URL}", flush=True)

# ---------------- CONNECTIONS ----------------
redis_client = redis.Redis(
    host=REDIS_HOST,
    port=6379,
    decode_responses=True
)

mongo_client = MongoClient(MONGO_URL)
db = mongo_client["flowqueue_db"]
task_collection = db["tasks"]

print("✅ Connected to Redis and MongoDB", flush=True)

# ---------------- MAIN LOOP ----------------
while RUNNING:
    try:
        print("⏳ Waiting for task...", flush=True)

        task_data = redis_client.blpop(QUEUES, timeout=5)

        if not task_data:
            print("🕒 No task yet (idle)", flush=True)
            continue

        queue_name, task_id = task_data
        print(f"📥 Pulled task {task_id} from {queue_name}", flush=True)

        task = task_collection.find_one({"_id": ObjectId(task_id)})

        if not task:
            print(f"❌ Task {task_id} not found in MongoDB", flush=True)
            continue

        # ---------------- MARK RUNNING ----------------
        task_collection.update_one(
            {"_id": ObjectId(task_id)},
            {"$set": {
                "status": "RUNNING",
                "started_at": datetime.utcnow()
            }}
        )

        print(f"⚙️ Executing task: {task['name']}", flush=True)

        # ---------------- EMAIL SIMULATION ----------------
        if task["name"] == "send_email":
            email = task.get("payload", {})

            to = email.get("to", "unknown@example.com")
            subject = email.get("subject", "(no subject)")
            body = email.get("body", "")

            print("📧 Simulating email sending...", flush=True)
            print(f"📨 To      : {to}", flush=True)
            print(f"📌 Subject : {subject}", flush=True)
            print(f"📝 Body    : {body}", flush=True)

            time.sleep(3)  # simulate SMTP delay

            print("✅ Email sent successfully", flush=True)

        else:
            # ---------------- GENERIC TASK ----------------
            time.sleep(3)
            print("✅ Generic task executed", flush=True)

        # ---------------- MARK COMPLETED ----------------
        task_collection.update_one(
            {"_id": ObjectId(task_id)},
            {"$set": {
                "status": "COMPLETED",
                "completed_at": datetime.utcnow()
            }}
        )

        print(f"🎉 Task {task_id} COMPLETED", flush=True)

    except Exception as e:
        print(f"🔥 Worker error: {e}", flush=True)
        time.sleep(2)

print("👋 Worker exited cleanly", flush=True)
