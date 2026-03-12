import uuid
from sqlalchemy import String, UUID
from sqlalchemy.orm import Mapped, mapped_column

from database_common.sql_database.auth.base import AuthBaseModel


class User(AuthBaseModel):
    """User model for storing user data"""

    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, unique=True
    )
    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)

    def __repr__(self):
        return f"<User(id={self.id}, email={self.email}, name={self.name})>"
