from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from src.models.project import Project
from src.repositories.project import ProjectRepository
from src.schemas.project import ProjectCreate, ProjectUpdate

class ProjectService:
    def __init__(self, db: Session):
        self.project_repo = ProjectRepository(db)

    def create_project(self, project_in: ProjectCreate, owner_id: int) -> Project:
        project = Project(
            name=project_in.name,
            description=project_in.description,
            owner_id=owner_id
        )
        return self.project_repo.create(project)

    def get_projects(self, owner_id: int, skip: int = 0, limit: int = 100) -> list[Project]:
        return self.project_repo.get_by_owner(owner_id, skip=skip, limit=limit)

    def get_project(self, project_id: int, user_id: int) -> Project:
        project = self.project_repo.get(project_id)
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
        if project.owner_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to access this project"
            )
        return project

    def update_project(self, project_id: int, project_in: ProjectUpdate, user_id: int) -> Project:
        project = self.get_project(project_id, user_id)  # handles existence and ownership checks
        update_data = project_in.model_dump(exclude_unset=True)
        return self.project_repo.update(project, update_data)

    def delete_project(self, project_id: int, user_id: int) -> None:
        project = self.get_project(project_id, user_id)  # handles existence and ownership checks
        self.project_repo.delete(project)
