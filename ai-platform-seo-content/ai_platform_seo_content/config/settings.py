from pydantic_settings import BaseSettings
from typing import Optional


class AppSettings(BaseSettings):
    disable_docs: bool = False
    environment: str = "development"


class DatabaseSettings(BaseSettings):
    host: str = "localhost"
    port: int = 5434
    username: str = "postgres"
    password: str = "postgres"
    database: str = "ai_platform_seo_content"

    @property
    def url(self) -> str:
        return f"postgresql://{self.username}:{self.password}@{self.host}:{self.port}/{self.database}"


class SerpAPISettings(BaseSettings):
    api_key: Optional[str] = None
    base_url: str = "https://serpapi.com/search"
    engine: str = "google"
    location: str = "United States"
    language: str = "en"


class OpenAISettings(BaseSettings):
    api_key: Optional[str] = None
    model: str = "gpt-4"
    max_tokens: int = 4000
    temperature: float = 0.7


class Settings(BaseSettings):
    app: AppSettings = AppSettings()
    database: DatabaseSettings = DatabaseSettings()
    serp_api: SerpAPISettings = SerpAPISettings()
    openai: OpenAISettings = OpenAISettings()

    class Config:
        env_file = ".env"
        env_nested_delimiter = "__"


config = Settings()
