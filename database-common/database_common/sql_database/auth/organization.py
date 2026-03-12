import uuid
from sqlalchemy import String, UUID
from sqlalchemy.orm import Mapped, mapped_column

from database_common.sql_database.auth.base import AuthBaseModel


class Organization(AuthBaseModel):
    """Organization model for storing organization data"""

    __tablename__ = "organizations"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, unique=True
    )
    name: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False, index=True
    )
    owner_email: Mapped[str] = mapped_column(String(255), nullable=False, index=True)

    def __repr__(self):
        return f"<Organization(id={self.id}, name={self.name}, owner_email={self.owner_email})>"
