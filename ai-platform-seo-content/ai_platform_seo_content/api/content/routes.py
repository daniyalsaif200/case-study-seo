from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from typing import Optional, List
from sqlalchemy.orm import Session

from ai_platform_seo_content.schemas.content import (
    ContentGenerationRequest,
    ContentGenerationResponse,
    JobStatus,
    JobListResponse,
    ContentValidationResult,
)
from ai_platform_seo_content.services.content_service import ContentService
from ai_platform_seo_content.dependencies.database import get_db
from api_common.api.logger import logger

router = APIRouter(prefix="/content", tags=["Content Generation"])


@router.post("/generate", response_model=ContentGenerationResponse)
async def create_content_generation_job(
    request: ContentGenerationRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """
    Create a new SEO content generation job.

    This endpoint creates a job that will:
    1. Analyze SERP results for the given topic
    2. Generate an SEO-optimized article outline
    3. Create high-quality content with proper structure
    4. Provide keyword analysis and linking suggestions
    5. Calculate quality metrics
    """
    try:
        content_service = ContentService(db)

        job = await content_service.create_content_job(request)

        logger.info(
            f"Created content generation job {job.id} for topic: {request.topic}"
        )

        return job

    except Exception as e:
        logger.error(f"Error creating content generation job: {str(e)}")
        raise HTTPException(
            status_code=500, detail=f"Failed to create content generation job: {str(e)}"
        )


@router.get("/jobs/{job_id}", response_model=ContentGenerationResponse)
async def get_job_status(job_id: int, db: Session = Depends(get_db)):
    """
    Get the status and details of a specific content generation job.

    Returns complete job information including:
    - Current status (pending, running, completed, failed)
    - Generated content (if completed)
    - Quality metrics and SEO analysis
    - Error details (if failed)
    """
    try:
        content_service = ContentService(db)
        job = content_service.get_job_status(job_id)
        return job

    except Exception as e:
        logger.error(f"Error getting job status for {job_id}: {str(e)}")
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")


@router.get("/jobs", response_model=dict)
async def list_jobs(
    status: Optional[JobStatus] = Query(None, description="Filter by job status"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
):
    """
    List content generation jobs with optional filtering and pagination.

    Supports filtering by status and pagination for efficient browsing
    of job history and current operations.
    """
    try:
        content_service = ContentService(db)
        result = content_service.list_jobs(
            status=status, page=page, page_size=page_size
        )
        return result

    except Exception as e:
        logger.error(f"Error listing jobs: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to list jobs: {str(e)}")


@router.post("/jobs/{job_id}/cancel", response_model=ContentGenerationResponse)
async def cancel_job(job_id: int, db: Session = Depends(get_db)):
    """
    Cancel a pending or running content generation job.

    Only jobs with status 'pending' or 'running' can be cancelled.
    Completed, failed, or already cancelled jobs cannot be cancelled.
    """
    try:
        content_service = ContentService(db)
        job = content_service.cancel_job(job_id)

        logger.info(f"Cancelled content generation job {job_id}")
        return job

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error cancelling job {job_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to cancel job: {str(e)}")


@router.post("/jobs/{job_id}/retry", response_model=ContentGenerationResponse)
async def retry_job(job_id: int, db: Session = Depends(get_db)):
    """
    Retry a failed content generation job.

    Only failed jobs can be retried, and each job has a maximum of 3 retry attempts.
    The job will be reset to pending status and processing will restart.
    """
    try:
        content_service = ContentService(db)
        job = content_service.retry_job(job_id)

        logger.info(f"Retrying content generation job {job_id}")
        return job

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error retrying job {job_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retry job: {str(e)}")


@router.get("/jobs/{job_id}/validate", response_model=ContentValidationResult)
async def validate_content(job_id: int, db: Session = Depends(get_db)):
    """
    Validate the generated content against SEO best practices.

    Performs comprehensive validation including:
    - Title and meta description length
    - Content word count and structure
    - Header hierarchy (H1, H2, H3)
    - Keyword optimization
    - Overall SEO compliance

    Returns validation results with issues and suggestions for improvement.
    """
    try:
        content_service = ContentService(db)
        validation_result = content_service.validate_content(job_id)
        return validation_result

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error validating content for job {job_id}: {str(e)}")
        raise HTTPException(
            status_code=500, detail=f"Failed to validate content: {str(e)}"
        )


@router.get("/jobs/{job_id}/analytics")
async def get_content_analytics(job_id: int, db: Session = Depends(get_db)):
    """
    Get detailed analytics and insights for generated content.

    Provides comprehensive analytics including:
    - Content statistics (word count, structure analysis)
    - SEO metrics and scores
    - Quality breakdown and keyword analysis
    - Generation performance metrics

    Useful for understanding content quality and optimization opportunities.
    """
    try:
        content_service = ContentService(db)
        analytics = content_service.get_content_analytics(job_id)
        return analytics

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error getting analytics for job {job_id}: {str(e)}")
        raise HTTPException(
            status_code=500, detail=f"Failed to get analytics: {str(e)}"
        )


@router.get("/jobs/{job_id}/content")
async def get_content_only(
    job_id: int,
    format: str = Query(
        "markdown", description="Content format: markdown, html, or plain"
    ),
    db: Session = Depends(get_db),
):
    """
    Get only the generated content for a completed job.

    Supports different output formats:
    - markdown: Original markdown format with headers
    - html: Converted to HTML format
    - plain: Plain text without formatting

    Useful for integrating generated content into other systems.
    """
    try:
        content_service = ContentService(db)
        job = content_service.get_job_status(job_id)

        if job.status != JobStatus.COMPLETED:
            raise HTTPException(
                status_code=400, detail="Content only available for completed jobs"
            )

        if not job.content:
            raise HTTPException(
                status_code=404, detail="No content available for this job"
            )

        content = job.content

        if format == "html":
            # Convert markdown to HTML (basic conversion)
            import re

            content = re.sub(r"^### (.*$)", r"<h3>\1</h3>", content, flags=re.MULTILINE)
            content = re.sub(r"^## (.*$)", r"<h2>\1</h2>", content, flags=re.MULTILINE)
            content = re.sub(r"^# (.*$)", r"<h1>\1</h1>", content, flags=re.MULTILINE)
            content = content.replace("\n\n", "</p><p>")
            content = f"<p>{content}</p>"
        elif format == "plain":
            # Remove markdown formatting
            import re

            content = re.sub(r"^#{1,6}\s*", "", content, flags=re.MULTILINE)
            content = re.sub(r"\*\*(.*?)\*\*", r"\1", content)
            content = re.sub(r"\*(.*?)\*", r"\1", content)

        return {
            "job_id": job_id,
            "title": job.title,
            "meta_description": job.meta_description,
            "content": content,
            "format": format,
            "word_count": len(content.split()),
            "generated_at": job.completed_at,
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting content for job {job_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get content: {str(e)}")


@router.get("/stats")
async def get_service_stats(db: Session = Depends(get_db)):
    """
    Get overall service statistics and performance metrics.

    Provides insights into:
    - Total jobs processed
    - Success/failure rates
    - Average processing time
    - Popular topics and keywords

    Useful for monitoring service health and usage patterns.
    """
    try:
        content_service = ContentService(db)

        # Get job counts by status
        all_jobs = content_service.list_jobs(page_size=1000)  # Get all jobs for stats
        jobs = all_jobs["jobs"]

        stats = {
            "total_jobs": len(jobs),
            "completed_jobs": len([j for j in jobs if j.status == JobStatus.COMPLETED]),
            "failed_jobs": len([j for j in jobs if j.status == JobStatus.FAILED]),
            "pending_jobs": len([j for j in jobs if j.status == JobStatus.PENDING]),
            "running_jobs": len([j for j in jobs if j.status == JobStatus.RUNNING]),
            "success_rate": 0,
            "average_quality_score": 0,
            "popular_topics": [],
            "service_health": "healthy",
        }

        if stats["total_jobs"] > 0:
            stats["success_rate"] = (
                stats["completed_jobs"] / stats["total_jobs"]
            ) * 100

        # Calculate average quality score for completed jobs
        completed_jobs = [
            j for j in jobs if j.status == JobStatus.COMPLETED and j.quality_metrics
        ]
        if completed_jobs:
            total_quality = sum(j.quality_metrics.quality_score for j in completed_jobs)
            stats["average_quality_score"] = total_quality / len(completed_jobs)

        # Get popular topics (simplified)
        topic_counts = {}
        for job in jobs:
            topic = job.topic.lower()
            topic_counts[topic] = topic_counts.get(topic, 0) + 1

        stats["popular_topics"] = sorted(
            topic_counts.items(), key=lambda x: x[1], reverse=True
        )[:5]

        # Determine service health
        if stats["failed_jobs"] > stats["completed_jobs"]:
            stats["service_health"] = "degraded"
        elif stats["running_jobs"] > 10:  # Too many running jobs might indicate issues
            stats["service_health"] = "busy"

        return stats

    except Exception as e:
        logger.error(f"Error getting service stats: {str(e)}")
        raise HTTPException(
            status_code=500, detail=f"Failed to get service stats: {str(e)}"
        )
