from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator

from ai_platform_seo_content.config.settings import config
from database_common.sql_database.seo_content.base import Base

# Create database engine
engine = create_engine(
    config.database.url,
    pool_pre_ping=True,
    pool_recycle=300,
    echo=config.app.environment == "development",
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def create_tables():
    """Create all database tables"""
    Base.metadata.create_all(bind=engine)


def get_db() -> Generator[Session, None, None]:
    """
    Database dependency for FastAPI routes.

    Provides a database session that is automatically closed
    after the request is completed.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class DatabaseManager:
    """Database manager for handling database operations"""

    def __init__(self):
        self.db = None

    def get_session(self) -> Session:
        """Get a database session"""
        if not self.db:
            self.db = SessionLocal()
        return self.db

    def close_session(self):
        """Close the database session"""
        if self.db:
            self.db.close()
            self.db = None
