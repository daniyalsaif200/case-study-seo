# AI Platform SEO Content Generation Service

An intelligent agent-based system that generates SEO-optimized articles by analyzing search engine results and producing high-quality, keyword-optimized content that ranks well while reading naturally.

## Features

- **SERP Analysis**: Analyzes top 10 search results for competitive landscape insights
- **Intelligent Content Generation**: Creates structured, SEO-optimized articles
- **Quality Scoring**: Evaluates content quality, SEO compliance, and readability
- **Linking Suggestions**: Provides internal and external linking recommendations
- **Job Management**: Tracks generation jobs with status monitoring
- **Content Validation**: Validates generated content against SEO best practices

## Quick Start

### Option 1: Use the Streamlit UI (Recommended) 🎨

1. **Start the service:**
   ```bash
   docker compose up ai-platform-seo-content
   ```

2. **Initialize database (in another terminal):**
   ```bash
   python init_db.py
   ```

3. **Launch the UI:**
   ```bash
   cd streamlit-ui
   pip install -r requirements.txt
   streamlit run app.py
   ```

4. **Open in browser:** http://localhost:8501

### Option 2: Use the API Directly

1. **Start the service:**
   ```bash
   docker-compose up ai-platform-seo-content
   ```

2. **Access API docs:** http://localhost:8113/docs

3. **Generate content:**
   ```bash
   curl -X POST "http://localhost:8113/content/generate" \
     -H "Content-Type: application/json" \
     -d '{
       "topic": "best productivity tools for remote teams",
       "target_word_count": 1500,
       "language": "en"
     }'
   ```

### Option 3: Run Python Example
```bash
cd ai-platform-seo-content
python example.py
```

## Architecture

The service uses a clean architecture with:

- **API Layer**: FastAPI routes for content generation endpoints
- **Service Layer**: Business logic for SERP analysis and content generation
- **Data Layer**: PostgreSQL database with SQLAlchemy ORM
- **External Integrations**: SERP API and OpenAI API (with fallback mock data)

## API Endpoints

- `POST /content/generate` - Create new content generation job
- `GET /content/jobs/{job_id}` - Get job status and results
- `GET /content/jobs` - List all jobs with filtering
- `GET /content/jobs/{job_id}/validate` - Validate content quality
- `GET /content/jobs/{job_id}/analytics` - Get detailed analytics
- `GET /content/stats` - Service statistics

## Configuration

The service works out of the box with mock data. For enhanced functionality, configure API keys in `envs/.ai_platform_seo_content.env`:

```env
# Optional - enables real SERP data
SERP_API__API_KEY=your_serpapi_key_here

# Optional - enables AI content generation
OPENAI__API_KEY=your_openai_api_key_here
```

## Output Quality

Generated articles include:
- SEO-optimized title and meta description
- Proper heading hierarchy (H1, H2, H3)
- Natural keyword integration
- Internal and external linking suggestions
- Quality metrics and validation results

For detailed documentation, see `ai-platform-seo-content/README.md`.
 