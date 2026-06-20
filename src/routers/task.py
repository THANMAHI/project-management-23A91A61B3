from fastapi import APIRouter, Depends, status, Response
from sqlalchemy.orm import Session
from src.database import get_db
from src.schemas.task import TaskUpdate, TaskResponse
from src.models.user import User
from src.services.auth import get_current_user
from src.services.task import TaskService

router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.get("/{id}", response_model=TaskResponse)
def get_task(
    id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    task_service = TaskService(db)
    return task_service.get_task(task_id=id, user_id=current_user.id)

@router.put("/{id}", response_model=TaskResponse)
def update_task(
    id: int,
    task_in: TaskUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    task_service = TaskService(db)
    return task_service.update_task(task_id=id, task_in=task_in, user_id=current_user.id)

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    task_service = TaskService(db)
    task_service.delete_task(task_id=id, user_id=current_user.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
