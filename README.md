FlowQueue – Distributed Task Scheduling System

FlowQueue is a distributed, asynchronous task scheduling system designed to execute background jobs reliably using Redis queues and worker processes, with real-time monitoring through a Flutter Web dashboard.

The system demonstrates how real-world applications handle email sending, background processing, retries, and priority-based execution without blocking the main application.

✨ Features

✅ Asynchronous task execution

✅ Priority-based scheduling (HIGH / MEDIUM / LOW)

✅ Redis-backed task queues

✅ MongoDB for persistent task storage

✅ Background worker with real-time logs

✅ Task lifecycle tracking (QUEUED → RUNNING → COMPLETED / FAILED)

✅ Graceful worker shutdown

✅ Simulated email sending use case

✅ Flutter Web dashboard for task submission and monitoring

✅ Fully Dockerized using Docker Compose

🏗️ System Architecture
Flutter Web Dashboard
        |
        v
FastAPI Scheduler API
        |
        v
      Redis
 (Priority Queues)
        |
        v
 Background Worker
        |
        v
    MongoDB
(Task Status Storage)

🛠️ Tech Stack
Layer	Technology
Frontend	Flutter Web
Backend API	FastAPI (Python)
Queue	Redis
Database	MongoDB
Worker	Python
Containerization	Docker
Orchestration	Docker Compose
📁 Project Structure
FlowQueue/
│
├── docker-compose.yml
│
├── scheduler_api/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── main.py
│       ├── database.py
│       ├── redis_client.py
│       ├── models/
│       │   └── task_model.py
│       └── routes/
│           └── task_route.py
│
├── worker/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── worker.py
│
└── flutter_dashboard/
    └── lib/
        └── main.dart

⚙️ How It Works

User submits a task from the Flutter Web dashboard.

Scheduler API:

Stores task details in MongoDB with status QUEUED

Pushes task ID into a Redis priority queue

Worker process:

Waits for tasks using Redis blocking operations

Picks tasks based on priority

Updates task status to RUNNING

Executes the task (e.g., simulated email sending)

Updates task status to COMPLETED

Dashboard polls task status and updates UI in real time.

▶️ How to Run the Project
🔹 Prerequisites

Docker Desktop installed and running

Flutter SDK installed

🔹 Start Backend Services
docker compose down
docker compose up -d --build


Verify containers:

docker ps


Expected containers:

flowqueue-scheduler

flowqueue-worker

flowqueue-redis

flowqueue-mongodb

🔹 Start Flutter Web Dashboard
cd flutter_dashboard
flutter pub get
flutter run -d chrome

📘 API Documentation

Open Swagger UI:

http://localhost:8000/docs

🔌 API Endpoints
➤ Create Task

POST /tasks/

{
  "name": "send_email",
  "priority": "HIGH",
  "payload": {
    "to": "user@example.com",
    "subject": "Welcome to FlowQueue",
    "body": "Your task system is working!"
  },
  "max_retries": 3
}

➤ Get Task Status

GET /tasks/{task_id}

{
  "task_id": "64f...",
  "status": "COMPLETED"
}

🖥️ Worker Logs (Execution Proof)
docker logs -f flowqueue-worker


Example output:

🚀 Worker started
📥 Pulled task from queue:high
⚙️ Executing task: send_email
📧 Simulating email sending...
✅ Email sent successfully
🎉 Task COMPLETED

📧 Simulated Email Sending

FlowQueue simulates email delivery as a background task:

Email details are passed via task payload

Worker logs show email content

Task status reflects execution progress

This models how production systems handle email sending asynchronously.

🎯 Key Concepts Demonstrated

Asynchronous background processing

Priority-based scheduling

Decoupled system architecture

Fault tolerance and durability

Graceful shutdown of workers

Real-time task monitoring

🚧 Future Enhancements

Retry with exponential backoff

Dead-letter queue

WebSocket-based real-time updates

Real SMTP email integration

Multiple worker scaling

Metrics and monitoring dashboard

Authentication and multi-user support

👨‍💻 Author

Varunkumaran G S

📜 License

This project is created for learning and educational purposes.
