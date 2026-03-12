FROM python:3.11-slim as base

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy common packages
COPY api-common/ ./api-common/
COPY database-common/ ./database-common/

# Install common packages
RUN pip install -e ./api-common/
RUN pip install -e ./database-common/

# Copy service-specific files
COPY ai-platform-seo-content/ ./ai-platform-seo-content/

# Install service dependencies
RUN pip install -e ./ai-platform-seo-content/

FROM base as ai-platform-seo-content

WORKDIR /app/ai-platform-seo-content

# Make startup script executable
RUN chmod +x ai_platform_seo_content/run_server.sh

EXPOSE 8000

CMD ["./ai_platform_seo_content/run_server.sh"]