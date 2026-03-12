import sqlalchemy
from sqlalchemy.orm import Session, sessionmaker, scoped_session
from contextlib import contextmanager


class SQLDatabase:
    def __init__(self, database_connection_string: str) -> None:
        self.engine: sqlalchemy.engine.Engine = sqlalchemy.create_engine(
            database_connection_string,
            pool_size=200,
            max_overflow=400,
            pool_timeout=30,
            pool_recycle=1800,
            pool_pre_ping=True,  # Enable connection health checks
            pool_reset_on_return="rollback",  # Always rollback on connection return
        )
        # Automatically create tables if they don't exist
        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine,
            expire_on_commit=False,  # Prevent lazy loading after commit
        )
        # Thread-local session for backward compatibility
        self._scoped_session = scoped_session(self.SessionLocal)

    def get_db_session(self) -> Session:
        """Create a new database session"""
        return self.SessionLocal()

    @contextmanager
    def session_scope(self):
        """Provide a transactional scope around a series of operations."""
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    @property
    def db(self) -> Session:
        """
        Backward compatibility property using scoped_session.
        Returns a thread-local session that is automatically managed.
        WARNING: You must call db.remove() or close() when done to return connection to pool.
        """
        return self._scoped_session()
