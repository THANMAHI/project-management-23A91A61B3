from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import IntegrityError
from src.database import engine, SessionLocal
from src.models.base import Base
from src.models.user import User
from src.models.project import Project
from src.services.auth import hash_password
from src.routers.auth import router as auth_router
from src.routers.user import router as user_router
from src.routers.project import router as project_router
from src.routers.task import router as task_router

# Lifespan manager to handle table creation and data seeding
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure all tables are created on startup
    Base.metadata.create_all(bind=engine)
    
    # Seed default developer/evaluator credentials
    db = SessionLocal()
    try:
        test_email = "test@example.com"
        test_user = db.query(User).filter(User.email == test_email).first()
        if not test_user:
            hashed_pwd = hash_password("testpassword")
            test_user = User(email=test_email, password_hash=hashed_pwd)
            db.add(test_user)
            db.commit()
            db.refresh(test_user)
            
            # Seed one project for the test user
            test_project = Project(
                name="Seeded Project",
                description="This project was seeded automatically on startup.",
                owner_id=test_user.id
            )
            db.add(test_project)
            db.commit()
    finally:
        db.close()
    yield

app = FastAPI(
    title="Project Management API",
    description="A containerized RESTful API for project and task management with JWT authentication.",
    version="1.0.0",
    lifespan=lifespan
)

# Register routers under the "/api" prefix
app.include_router(auth_router, prefix="/api")
app.include_router(user_router, prefix="/api")
app.include_router(project_router, prefix="/api")
app.include_router(task_router, prefix="/api")

# Centralized validation error handler (forces a 400 Bad Request instead of FastAPI's default 422)
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = []
    for error in exc.errors():
        # Clean up details for client consumption
        errors.append({
            "field": " -> ".join(str(loc) for loc in error.get("loc", [])[1:]),
            "message": error.get("msg"),
            "type": error.get("type")
        })
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "error": "Input validation failed",
            "details": errors
        }
    )

# Centralized database integrity constraint failure handler
@app.exception_handler(IntegrityError)
async def integrity_exception_handler(request: Request, exc: IntegrityError):
    msg = str(exc.orig) if exc.orig else str(exc)
    detail = "Database integrity violation"
    if "unique" in msg.lower() or "duplicate key" in msg.lower():
        detail = "A resource with this unique identifier already exists."
    elif "foreign key" in msg.lower():
        detail = "Referenced resource does not exist (foreign key constraint failure)."
        
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"error": detail}
    )

# Centralized general unexpected exception handler
@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    # Standard security protocol: never expose traceback/system details to client
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"error": "An unexpected error occurred. Please contact the administrator."}
    )

@app.get("/health", tags=["health"])
def health_check():
    return {"status": "healthy"}
