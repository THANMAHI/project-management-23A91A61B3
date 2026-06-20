from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from src.models.task import Task
from src.repositories.task import TaskRepository
from src.services.project import ProjectService
from src.schemas.task import TaskCreate, TaskUpdate

class TaskService:
    def __init__(self, db: Session):
        self.task_repo = TaskRepository(db)
        self.project_service = ProjectService(db)

    def create_task(self, project_id: int, task_in: TaskCreate, user_id: int) -> Task:
        # Verify parent project exists and user owns it
        self.project_service.get_project(project_id, user_id)
        
        task = Task(
            title=task_in.title,
            description=task_in.description,
            status=task_in.status,
            due_date=task_in.due_date,
            project_id=project_id
        )
        return self.task_repo.create(task)

    def get_project_tasks(self, project_id: int, user_id: int, skip: int = 0, limit: int = 100) -> list[Task]:
        # Verify parent project exists and user owns it
        self.project_service.get_project(project_id, user_id)
        return self.task_repo.get_by_project(project_id, skip=skip, limit=limit)

    def get_task(self, task_id: int, user_id: int) -> Task:
        task = self.task_repo.get(task_id)
        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )
        # Verify ownership of parent project
        self.project_service.get_project(task.project_id, user_id)
        return task

    def update_task(self, task_id: int, task_in: TaskUpdate, user_id: int) -> Task:
        task = self.get_task(task_id, user_id)  # handles task existence & project ownership checks
        update_data = task_in.model_dump(exclude_unset=True)
        return self.task_repo.update(task, update_data)

    def delete_task(self, task_id: int, user_id: int) -> None:
        task = self.get_task(task_id, user_id)  # handles task existence & project ownership checks
        self.task_repo.delete(task)
