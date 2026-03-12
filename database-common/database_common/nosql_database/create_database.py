from typing import List

import motor.motor_asyncio
from beanie import init_beanie, Document


class BeanieDBClient:
    def __init__(self, conn_str: str, db_name: str) -> None:
        self.db_client = motor.motor_asyncio.AsyncIOMotorClient(conn_str)
        self.db_name = self.db_client.get_database(db_name)

    async def init_beanie(self, document_models: List[Document]) -> None:
        await init_beanie(
            database=self.db_name,
            document_models=document_models,
        )
