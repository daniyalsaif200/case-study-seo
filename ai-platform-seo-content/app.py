from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from ai_platform_seo_content.api.content.routes import router as content_router
from ai_platform_seo_content.config.settings import config

from api_common.api.logger import logger

docs_url = None if config.app.disable_docs else "/docs"
app = FastAPI(
    title="AI Platform SEO Content Service",
    description="""
    SEO Content Generation service for AI Platform.
    
    Features:
    - Intelligent SERP analysis and content generation
    - SEO-optimized article creation
    - Job management with status tracking
    - Quality scoring and validation
    - Internal and external linking suggestions
    """,
    version="1.0.0",
    docs_url=docs_url,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    response = await call_next(request)
    logger.info(f"{request.method} {request.url.path} - status {response.status_code}")
    return response


app.include_router(content_router)


@app.get("/", tags=["Root"])
@app.head("/", tags=["Root"])
async def root():
    """Root endpoint - service status"""
    return {"detail": "ai-platform seo-content service is running"}


@app.get("/health", tags=["Health"])
@app.head("/health", tags=["Health"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "ai-platform-seo-content",
        "version": "1.0.0",
    }
