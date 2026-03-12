import uuid

from sqlalchemy import Column, String, Text, Boolean, DateTime, Index, ForeignKey
from sqlalchemy.dialects.postgresql import UUID

from database_common.sql_database.auth.base import AuthBaseModel


class APIKeysTable(AuthBaseModel):
    """Stores hashed API keys for authentication"""

    __tablename__ = "api_keys"

    # Primary identifier
    id = Column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, nullable=False
    )

    # Organization and key information
    org_id = Column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
        comment="Organization identifier (foreign key to organizations.id)",
    )
    langfuse_key = Column(
        Text,
        nullable=False,
        comment="Langfuse credentials (format: sk-lf-{uuid}:pk-lf-{uuid})",
    )
    api_key_name = Column(
        String(255),
        nullable=False,
        comment="Human-readable name for the API key",
    )

    # HMAC-SHA256 hash for fast lookup and verification
    key_hash = Column(
        String(64),
        nullable=False,
        unique=True,
        index=True,
        comment="HMAC-SHA256 hash for O(1) database lookup and verification",
    )

    # Timestamps
    # Note: created_at is inherited from AuthBaseModel
    last_used_at = Column(
        DateTime(timezone=True),
        nullable=True,
        comment="Timestamp of last successful authentication",
    )

    # Status flag
    is_active = Column(
        Boolean,
        default=True,
        nullable=False,
        index=True,
        comment="Whether the key is active (soft delete flag)",
    )

    # Define indexes
    __table_args__ = (
        Index("idx_api_keys_key_hash", "key_hash"),  # Critical for O(1) lookup!
        Index("idx_api_keys_org_id", "org_id"),
        Index("idx_api_keys_is_active", "is_active"),
    )
