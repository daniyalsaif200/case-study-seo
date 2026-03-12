from setuptools import setup, find_packages

setup(
    name="ai-platform-seo-content",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "fastapi>=0.104.1",
        "uvicorn>=0.24.0",
        "pydantic>=2.5.0",
        "pydantic-settings>=2.0.0",
        "sqlalchemy>=2.0.23",
        "alembic>=1.13.0",
        "psycopg2-binary>=2.9.9",
        "python-multipart>=0.0.6",
        "httpx>=0.25.2",
        "beautifulsoup4>=4.12.2",
        "openai>=1.3.0",
        "python-dotenv>=1.0.0",
        "requests>=2.31.0",
        "lxml>=4.9.3",
        "nltk>=3.8.1",
        "textstat>=0.7.3",
        "loguru>=0.7.0",
    ],
    python_requires=">=3.11",
)
