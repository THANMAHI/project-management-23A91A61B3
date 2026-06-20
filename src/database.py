from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.config import settings

# Create database engine
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,  # checks connection health before executing queries
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Session per request helper dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
