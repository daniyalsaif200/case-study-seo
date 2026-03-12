"""Common schemas for all AI Platform services."""

import uuid
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class BaseTimestampedModel(BaseModel):
    """Base model with timestamp fields."""

    created_at: datetime = Field(
        ..., description="Timestamp when the record was created"
    )
    updated_at: datetime = Field(
        ..., description="Timestamp when the record was last updated"
    )


class BaseUUIDModel(BaseModel):
    """Base model with UUID identifier."""

    id: uuid.UUID = Field(..., description="Unique identifier")


class BasePaginationParams(BaseModel):
    """Base pagination parameters."""

    page: int = Field(1, ge=1, description="Page number (must be >= 1)")
    page_size: int = Field(
        50, ge=1, le=100, description="Page size (must be between 1 and 100)"
    )


class BasePaginatedResponse(BaseModel):
    """Base paginated response."""

    total: int = Field(..., description="Total number of items")
    page: int = Field(..., description="Current page number")
    page_size: int = Field(..., description="Number of items per page")


class BaseSuccessResponse(BaseModel):
    """Base success response."""

    message: str = Field(..., description="Success message")


class BaseErrorResponse(BaseModel):
    """Base error response."""

    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Detailed error information")
