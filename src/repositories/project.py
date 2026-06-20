from sqlalchemy.orm import Session
from src.models.project import Project
from src.repositories.base import BaseRepository

class ProjectRepository(BaseRepository[Project]):
    def __init__(self, db: Session):
        super().__init__(Project, db)

    def get_by_owner(self, owner_id: int, skip: int = 0, limit: int = 100) -> list[Project]:
        return (
            self.db.query(self.model)
            .filter(self.model.owner_id == owner_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
