#!/bin/bash

# Wait for database to be ready
echo "Waiting for database to be ready..."
sleep 10

# Initialize database tables
echo "Creating database tables..."
python -c "
import sys
sys.path.append('/app/ai-platform-seo-content')
sys.path.append('/app/database-common')
sys.path.append('/app/api-common')

from database_common.sql_database.seo_content.base import Base
from sqlalchemy import create_engine
from ai_platform_seo_content.config.settings import config

engine = create_engine(config.database.url)
Base.metadata.create_all(bind=engine)
print('Database tables created successfully!')
"

# Start the server
echo "Starting SEO Content Generation Service..."
exec python -m uvicorn app:app --host 0.0.0.0 --port 8000