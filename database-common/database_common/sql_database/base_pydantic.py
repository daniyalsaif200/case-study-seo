# schemas.py or models.py
from pydantic import BaseModel as Pydantic_BaseModel
from datetime import datetime as Pydantic_datetime
from typing import Optional


class BasePydantic(Pydantic_BaseModel):
    created_at: Optional[Pydantic_datetime] = None
    updated_at: Optional[Pydantic_datetime] = None
    is_deleted: bool = False

    class Config:
        from_attributes = True  # Important! Enables ORM mode
