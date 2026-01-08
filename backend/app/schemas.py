from pydantic import BaseModel, Field
from typing import Optional, Dict, Any


class TaskCreate(BaseModel):
    title: str
    description: Optional[str]
    metadata: Dict[str, Any] = Field(default_factory=dict)


class TaskOut(TaskCreate):
    id: int


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
