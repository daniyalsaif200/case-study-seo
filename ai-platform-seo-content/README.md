# AI Platform SEO Content Generation Service

An intelligent agent-based system that generates SEO-optimized articles by analyzing search engine results and producing high-quality, keyword-optimized content that ranks well while reading naturally.

## Features

- **SERP Analysis**: Analyzes top 10 search results for competitive landscape insights
- **Intelligent Content Generation**: Creates structured, SEO-optimized articles
- **Quality Scoring**: Evaluates content quality, SEO compliance, and readability
- **Linking Suggestions**: Provides internal and external linking recommendations
- **Job Management**: Tracks generation jobs with status monitoring
- **Content Validation**: Validates generated content against SEO best practices

## Architecture

The service follows a clean architecture pattern with:

- **API Layer**: FastAPI routes for content generation endpoints
- **Service Layer**: Business logic for SERP analysis and content generation
- **Data Layer**: PostgreSQL database with SQLAlchemy ORM
- **External Integrations**: SERP API and OpenAI API (with fallback mock data)

## API Endpoints

### Content Generation
- `POST /content/generate` - Create new content generation job
- `GET /content/jobs/{job_id}` - Get job status and results
- `GET /content/jobs` - List all jobs with filtering
- `POST /content/jobs/{job_id}/cancel` - Cancel a running job
- `POST /content/jobs/{job_id}/retry` - Retry a failed job

### Content Analysis
- `GET /content/jobs/{job_id}/validate` - Validate content against SEO criteria
- `GET /content/jobs/{job_id}/analytics` - Get detailed content analytics
- `GET /content/jobs/{job_id}/content` - Get content in different formats
- `GET /content/stats` - Service statistics and health metrics

## Input Structure

```json
{
  "topic": "best productivity tools for remote teams",
  "target_word_count": 1500,
  "language": "en"
}
```

## Output Structure

The service generates:

- **Article Content**: Complete article with proper heading hierarchy (H1, H2, H3)
- **SEO Metadata**: Title tag, meta description, keyword analysis
- **Quality Metrics**: SEO score, readability score, overall quality score
- **Linking Suggestions**: 3-5 internal links and 2-4 external references
- **Content Analytics**: Word count, structure analysis, keyword density

## Getting Started

### Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local development)
- PostgreSQL 15+ (handled by Docker)

### Running with Docker

1. **Start the service**:
   ```bash
   docker-compose up ai-platform-seo-content
   ```

2. **Access the API**:
   - Service: http://localhost:8113
   - Documentation: http://localhost:8113/docs

### Configuration

Environment variables can be set in `envs/.ai_platform_seo_content.env`:

```env
# Optional API keys (service works with mock data if not provided)
SERP_API__API_KEY=your_serpapi_key_here
OPENAI__API_KEY=your_openai_api_key_here

# Database configuration (handled by Docker)
DATABASE__HOST=seo-content-postgres
DATABASE__PORT=5432
DATABASE__USERNAME=postgres
DATABASE__PASSWORD=postgres
DATABASE__DATABASE=ai_platform_seo_content
```

## Example Usage

### 1. Generate Content

```bash
curl -X POST "http://localhost:8113/content/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "best productivity tools for remote teams",
    "target_word_count": 1500,
    "language": "en"
  }'
```

Response:
```json
{
  "id": 1,
  "topic": "best productivity tools for remote teams",
  "status": "running",
  "created_at": "2025-03-08T10:30:00Z"
}
```

### 2. Check Job Status

```bash
curl "http://localhost:8113/content/jobs/1"
```

### 3. Get Generated Content

```bash
curl "http://localhost:8113/content/jobs/1/content?format=markdown"
```

## Content Quality

The service ensures high-quality output through:

- **SEO Optimization**: Proper keyword density, meta tags, header structure
- **Readability**: Natural language that doesn't feel robotic
- **Structure**: Logical flow with proper H1/H2/H3 hierarchy
- **Validation**: Automated checks against SEO best practices
- **Scoring**: Quality metrics for continuous improvement

## SERP Analysis

The service analyzes search results to understand:

- **Content Themes**: Common topics covered by top-ranking pages
- **Keyword Patterns**: Frequently used terms and phrases
- **Structure Analysis**: Common content organization patterns
- **Competitive Insights**: What makes content rank well

## Fallback Behavior

The service is designed to work without external API keys:

- **SERP Data**: Uses realistic mock search results if SERP API key not provided
- **Content Generation**: Creates high-quality content using templates if OpenAI API not available
- **Quality Scoring**: Uses built-in algorithms for content evaluation

## Monitoring

The service provides comprehensive monitoring:

- **Job Status Tracking**: Real-time status updates for all generation jobs
- **Quality Metrics**: Detailed scoring and analytics for each piece of content
- **Service Health**: Overall statistics and performance monitoring
- **Error Handling**: Graceful failure handling with retry mechanisms

## Development

For local development:

1. **Install dependencies**:
   ```bash
   cd ai-platform-seo-content
   pip install -e .
   ```

2. **Run locally**:
   ```bash
   uvicorn app:app --reload --port 8000
   ```

## Integration

The service integrates with the existing AI Platform architecture:

- **Database Common**: Uses shared database utilities and models
- **API Common**: Leverages common API patterns and base services
- **Docker Integration**: Follows established containerization patterns
- **Environment Management**: Uses consistent configuration patterns

This service demonstrates a complete, production-ready implementation of an AI-powered content generation system with proper architecture, error handling, and monitoring capabilities.