from src.routers.auth import router as auth_router
from src.routers.user import router as user_router
from src.routers.project import router as project_router
from src.routers.task import router as task_router

__all__ = ["auth_router", "user_router", "project_router", "task_router"]
