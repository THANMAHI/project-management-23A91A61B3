import datetime
from pydantic import BaseModel, Field
from src.models.task import TaskStatus

class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: str | None = Field(None, max_length=1000)
    status: TaskStatus = Field(default=TaskStatus.TODO)
    due_date: datetime.datetime | None = None

class TaskCreate(TaskBase):
    pass

class TaskUpdate(BaseModel):
    title: str | None = Field(None, min_length=1, max_length=255)
    description: str | None = Field(None, max_length=1000)
    status: TaskStatus | None = None
    due_date: datetime.datetime | None = None

class TaskResponse(TaskBase):
    id: int
    project_id: int
    created_at: datetime.datetime
    updated_at: datetime.datetime

    class Config:
        from_attributes = True
