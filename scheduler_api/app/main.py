from fastapi import FastAPI
from app.routes.task_route import router as task_router


app = FastAPI(title="Distributed Task Scheduling System")
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # allow Flutter Web
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"status": "Scheduler running"}

app.include_router(task_router)
