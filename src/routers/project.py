from fastapi import APIRouter, Depends, status, Response
from sqlalchemy.orm import Session
from src.database import get_db
from src.schemas.project import ProjectCreate, ProjectUpdate, ProjectResponse
from src.schemas.task import TaskCreate, TaskResponse
from src.models.user import User
from src.services.auth import get_current_user
from src.services.project import ProjectService
from src.services.task import TaskService

router = APIRouter(prefix="/projects", tags=["projects"])

@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(
    project_in: ProjectCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project_service = ProjectService(db)
    return project_service.create_project(project_in, owner_id=current_user.id)

@router.get("", response_model=list[ProjectResponse])
def list_projects(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project_service = ProjectService(db)
    return project_service.get_projects(owner_id=current_user.id)

@router.get("/{id}", response_model=ProjectResponse)
def get_project(
    id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project_service = ProjectService(db)
    return project_service.get_project(project_id=id, user_id=current_user.id)

@router.put("/{id}", response_model=ProjectResponse)
def update_project(
    id: int,
    project_in: ProjectUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project_service = ProjectService(db)
    return project_service.update_project(project_id=id, project_in=project_in, user_id=current_user.id)

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project_service = ProjectService(db)
    project_service.delete_project(project_id=id, user_id=current_user.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

# Nested Tasks Routing

@router.post("/{projectId}/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task_for_project(
    projectId: int,
    task_in: TaskCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    task_service = TaskService(db)
    return task_service.create_task(project_id=projectId, task_in=task_in, user_id=current_user.id)

@router.get("/{projectId}/tasks", response_model=list[TaskResponse])
def list_tasks_for_project(
    projectId: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    task_service = TaskService(db)
    return task_service.get_project_tasks(project_id=projectId, user_id=current_user.id)
