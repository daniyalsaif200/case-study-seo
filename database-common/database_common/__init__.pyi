from typing import Any, List, Type, Optional

from beanie import Document
from sqlalchemy.ext.declarative import DeclarativeMeta
from sqlalchemy.orm import Session
from datetime import datetime as Pydantic_datetime

class BaseModel(DeclarativeMeta):
    __abstract__: bool
    created_at: Any
    updated_at: Any
    is_deleted: bool

class BaseSQLModel:
    created_at: Pydantic_datetime
    updated_at: Pydantic_datetime
    is_deleted: bool

class BasePydantic:
    created_at: Optional[Pydantic_datetime]
    updated_at: Optional[Pydantic_datetime]
    is_deleted: bool

class SQLDatabase:
    engine: Any
    db: Session
    def __init__(self, database_connection_string: str) -> None: ...

class BeanieDBClient:
    db_client: Any
    db_name: Any
    def __init__(self, conn_str: str, db_name: str) -> None: ...
    async def init_beanie(self, document_models: List[Type[Document]]) -> None: ...
