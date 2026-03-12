"""Common dependencies for all AI Platform services."""

from typing import Generator
from sqlalchemy.orm import Session


def get_db_session_dependency(sql_database_instance) -> Generator[Session, None, None]:
    """
    Factory function to create a database session dependency.

    Args:
        sql_database_instance: The SQLDatabase instance from injector

    Returns:
        FastAPI dependency function for database session
    """

    def get_db_session() -> Generator[Session, None, None]:
        """
        FastAPI dependency for database session.

        Yields:
            Database session instance
        """
        session = sql_database_instance.get_db_session()
        try:
            yield session
        finally:
            session.close()

    return get_db_session


def get_current_user_dependency():
    """
    Placeholder for current authenticated user dependency.

    TODO: Implement when authentication is standardized across services
    """

    def get_current_user():
        """
        FastAPI dependency for current authenticated user.

        Returns:
            Current user or None if not authenticated
        """
        # Placeholder for future authentication
        return None

    return get_current_user
