from sqlalchemy.orm import Session
from src.models.task import Task
from src.repositories.base import BaseRepository

class TaskRepository(BaseRepository[Task]):
    def __init__(self, db: Session):
        super().__init__(Task, db)

    def get_by_project(self, project_id: int, skip: int = 0, limit: int = 100) -> list[Task]:
        return (
            self.db.query(self.model)
            .filter(self.model.project_id == project_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
