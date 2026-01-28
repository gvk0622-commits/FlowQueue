from pydantic import BaseModel
from typing import Dict

class TaskCreate(BaseModel):
    name: str
    priority: str
    payload: Dict
    max_retries: int = 3
