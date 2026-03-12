from typing import Optional, List, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session

from database_common.sql_database.seo_content.base import (
    ContentGenerationJob,
    JobStatus,
)
from ai_platform_seo_content.schemas.content import (
    ContentGenerationRequest,
    ContentGenerationResponse,
    ContentGenerationJobUpdate,
)
from ai_platform_seo_content.services.serp_analyzer import SerpAnalyzer
from ai_platform_seo_content.services.content_generator import ContentGenerator
from api_common.api.base_service import BaseService
from api_common.api.logger import logger


class ContentService(
    BaseService[
        ContentGenerationJob, ContentGenerationRequest, ContentGenerationJobUpdate
    ]
):
    """Main service for managing SEO content generation jobs"""

    def __init__(self, db: Session):
        # Create a simple database object wrapper
        class DBWrapper:
            def __init__(self, session):
                self.db = session

        db_object = DBWrapper(db)
        super().__init__(ContentGenerationJob, db_object)
        self.serp_analyzer = SerpAnalyzer()
        self.content_generator = ContentGenerator()

    async def create_content_job(
        self, request: ContentGenerationRequest
    ) -> ContentGenerationResponse:
        """Create a new content generation job"""

        try:
            # Create job record
            job = self.create(request)

            # Start the content generation process asynchronously
            await self._process_content_generation(job.id)

            return self._job_to_response(job)

        except Exception as e:
            logger.error(f"Error creating content job: {str(e)}")
            raise

    async def _process_content_generation(self, job_id: int) -> None:
        """Process content generation for a job"""

        try:
            # Update job status to running
            self.update(job_id, ContentGenerationJobUpdate(status=JobStatus.RUNNING))

            job = self.get(job_id)

            # Step 1: Analyze SERP results
            logger.info(f"Starting SERP analysis for job {job_id}")
            serp_results = await self.serp_analyzer.get_serp_results(job.topic)
            serp_analysis = self.serp_analyzer.analyze_serp_themes(serp_results)

            # Step 2: Generate content outline
            logger.info(f"Generating content outline for job {job_id}")
            outline = self.serp_analyzer.generate_content_outline(
                serp_analysis, job.topic
            )

            # Step 3: Generate article content
            logger.info(f"Generating article content for job {job_id}")
            article_data = await self.content_generator.generate_article(
                topic=job.topic,
                outline=outline,
                serp_analysis=serp_analysis,
                target_word_count=job.target_word_count,
            )

            # Step 4: Update job with generated content
            update_data = ContentGenerationJobUpdate(
                status=JobStatus.COMPLETED,
                title=article_data["title"],
                meta_description=article_data["meta_description"],
                content=article_data["content"],
                outline=outline,
                keywords_analysis=article_data["keywords_analysis"].dict(),
                internal_links=[link.dict() for link in article_data["internal_links"]],
                external_links=[link.dict() for link in article_data["external_links"]],
                quality_score=article_data["quality_metrics"].quality_score,
                seo_score=article_data["quality_metrics"].seo_score,
                readability_score=article_data["quality_metrics"].readability_score,
            )

            updated_job = self.update(job_id, update_data)

            # Set completion timestamp
            updated_job.completed_at = datetime.utcnow()
            self.db_object.db.commit()

            logger.info(f"Content generation completed for job {job_id}")

        except Exception as e:
            logger.error(
                f"Error processing content generation for job {job_id}: {str(e)}"
            )

            # Update job with error status
            error_update = ContentGenerationJobUpdate(
                status=JobStatus.FAILED, error_message=str(e)
            )

            job = self.get(job_id)
            job.retry_count += 1

            self.update(job_id, error_update)

            # If retry count is less than 3, could implement retry logic here
            if job.retry_count < 3:
                logger.info(
                    f"Job {job_id} will be retried (attempt {job.retry_count + 1})"
                )
                # Could implement retry logic with exponential backoff

    def get_job_status(self, job_id: int) -> ContentGenerationResponse:
        """Get the current status of a content generation job"""
        job = self.get(job_id)
        return self._job_to_response(job)

    def list_jobs(
        self, status: Optional[JobStatus] = None, page: int = 1, page_size: int = 20
    ) -> Dict[str, Any]:
        """List content generation jobs with optional filtering"""

        filters = []
        if status:
            filters.append((ContentGenerationJob.status == status))

        # Add pagination
        offset = (page - 1) * page_size

        query = self.db_object.db.query(ContentGenerationJob)
        if filters:
            from sqlalchemy import and_

            query = query.filter(and_(*filters))

        total = query.count()
        jobs = query.offset(offset).limit(page_size).all()

        return {
            "jobs": [self._job_to_response(job) for job in jobs],
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": (total + page_size - 1) // page_size,
        }

    def cancel_job(self, job_id: int) -> ContentGenerationResponse:
        """Cancel a pending or running job"""
        job = self.get(job_id)

        if job.status in [JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED]:
            raise ValueError(f"Cannot cancel job with status: {job.status}")

        update_data = ContentGenerationJobUpdate(status=JobStatus.CANCELLED)
        updated_job = self.update(job_id, update_data)

        return self._job_to_response(updated_job)

    def retry_job(self, job_id: int) -> ContentGenerationResponse:
        """Retry a failed job"""
        job = self.get(job_id)

        if job.status != JobStatus.FAILED:
            raise ValueError(
                f"Can only retry failed jobs. Current status: {job.status}"
            )

        if job.retry_count >= 3:
            raise ValueError("Maximum retry attempts reached")

        # Reset job to pending status
        update_data = ContentGenerationJobUpdate(
            status=JobStatus.PENDING, error_message=None
        )

        updated_job = self.update(job_id, update_data)

        # Start processing again
        # In a real implementation, this would be handled by a background task queue
        # For now, we'll just update the status

        return self._job_to_response(updated_job)

    def validate_content(self, job_id: int) -> Dict[str, Any]:
        """Validate the generated content against SEO criteria"""
        job = self.get(job_id)

        if job.status != JobStatus.COMPLETED:
            raise ValueError("Can only validate completed jobs")

        if not job.content:
            raise ValueError("No content available for validation")

        validation_results = {
            "is_valid": True,
            "issues": [],
            "suggestions": [],
            "seo_compliance": {},
        }

        # Check title length
        if job.title:
            title_length = len(job.title)
            if title_length < 30:
                validation_results["issues"].append(
                    "Title is too short (< 30 characters)"
                )
                validation_results["is_valid"] = False
            elif title_length > 60:
                validation_results["issues"].append(
                    "Title is too long (> 60 characters)"
                )
                validation_results["is_valid"] = False

            validation_results["seo_compliance"]["title_length_ok"] = (
                30 <= title_length <= 60
            )

        # Check meta description length
        if job.meta_description:
            meta_length = len(job.meta_description)
            validation_results["seo_compliance"]["meta_description_length_ok"] = (
                120 <= meta_length <= 160
            )

            if meta_length < 120:
                validation_results["suggestions"].append(
                    "Meta description could be longer for better SEO"
                )
            elif meta_length > 160:
                validation_results["issues"].append(
                    "Meta description is too long (> 160 characters)"
                )
                validation_results["is_valid"] = False

        # Check content length
        if job.content:
            word_count = len(job.content.split())
            validation_results["seo_compliance"]["adequate_word_count"] = (
                word_count >= 1000
            )

            if word_count < 1000:
                validation_results["issues"].append(
                    "Content is too short for good SEO (< 1000 words)"
                )
                validation_results["is_valid"] = False

        # Check header structure
        if job.content:
            has_h2 = "##" in job.content
            has_h3 = "###" in job.content
            validation_results["seo_compliance"]["proper_header_structure"] = (
                has_h2 and has_h3
            )

            if not has_h2:
                validation_results["issues"].append("Content lacks H2 headers")
                validation_results["is_valid"] = False

            if not has_h3:
                validation_results["suggestions"].append(
                    "Consider adding H3 subheaders for better structure"
                )

        # Check keyword optimization
        if job.quality_score:
            validation_results["seo_compliance"]["good_quality_score"] = (
                job.quality_score >= 70
            )

            if job.quality_score < 70:
                validation_results["suggestions"].append(
                    "Content quality score could be improved"
                )

        return validation_results

    def get_content_analytics(self, job_id: int) -> Dict[str, Any]:
        """Get analytics and insights for generated content"""
        job = self.get(job_id)

        if job.status != JobStatus.COMPLETED:
            raise ValueError("Analytics only available for completed jobs")

        analytics = {
            "job_id": job_id,
            "topic": job.topic,
            "generation_time": None,
            "content_stats": {},
            "seo_metrics": {},
            "quality_breakdown": {},
        }

        # Calculate generation time
        if job.created_at and job.completed_at:
            generation_time = (job.completed_at - job.created_at).total_seconds()
            analytics["generation_time"] = f"{generation_time:.1f} seconds"

        # Content statistics
        if job.content:
            content = job.content
            analytics["content_stats"] = {
                "word_count": len(content.split()),
                "character_count": len(content),
                "paragraph_count": len([p for p in content.split("\n\n") if p.strip()]),
                "header_count": content.count("#"),
                "h2_count": content.count("##") - content.count("###"),
                "h3_count": content.count("###"),
            }

        # SEO metrics
        analytics["seo_metrics"] = {
            "quality_score": job.quality_score,
            "seo_score": job.seo_score,
            "readability_score": job.readability_score,
            "internal_links_count": len(job.internal_links or []),
            "external_links_count": len(job.external_links or []),
        }

        # Quality breakdown
        if job.keywords_analysis:
            keywords_data = job.keywords_analysis
            analytics["quality_breakdown"] = {
                "primary_keywords": keywords_data.get("primary_keywords", []),
                "secondary_keywords_count": len(
                    keywords_data.get("secondary_keywords", [])
                ),
                "keyword_density": keywords_data.get("keyword_density", {}),
                "top_keywords": dict(
                    list(keywords_data.get("keyword_density", {}).items())[:5]
                ),
            }

        return analytics

    def _job_to_response(self, job: ContentGenerationJob) -> ContentGenerationResponse:
        """Convert database job to response schema"""

        # Parse JSON fields safely
        outline = None
        if job.outline:
            try:
                from ai_platform_seo_content.schemas.content import ContentOutline

                outline = ContentOutline(**job.outline)
            except:
                pass

        keywords_analysis = None
        if job.keywords_analysis:
            try:
                from ai_platform_seo_content.schemas.content import KeywordAnalysis

                keywords_analysis = KeywordAnalysis(**job.keywords_analysis)
            except:
                pass

        internal_links = None
        if job.internal_links:
            try:
                from ai_platform_seo_content.schemas.content import (
                    InternalLinkSuggestion,
                )

                internal_links = [
                    InternalLinkSuggestion(**link) for link in job.internal_links
                ]
            except:
                pass

        external_links = None
        if job.external_links:
            try:
                from ai_platform_seo_content.schemas.content import (
                    ExternalLinkSuggestion,
                )

                external_links = [
                    ExternalLinkSuggestion(**link) for link in job.external_links
                ]
            except:
                pass

        quality_metrics = None
        if all([job.quality_score, job.seo_score, job.readability_score]):
            try:
                from ai_platform_seo_content.schemas.content import QualityMetrics

                quality_metrics = QualityMetrics(
                    quality_score=job.quality_score,
                    seo_score=job.seo_score,
                    readability_score=job.readability_score,
                    word_count=len(job.content.split()) if job.content else 0,
                    keyword_optimization=True,  # Could be calculated
                    header_structure_valid="##" in (job.content or ""),
                )
            except:
                pass

        return ContentGenerationResponse(
            id=job.id,
            topic=job.topic,
            target_word_count=job.target_word_count,
            language=job.language,
            status=JobStatus(job.status),
            title=job.title,
            meta_description=job.meta_description,
            content=job.content,
            outline=outline,
            keywords_analysis=keywords_analysis,
            internal_links=internal_links,
            external_links=external_links,
            quality_metrics=quality_metrics,
            error_message=job.error_message,
            retry_count=job.retry_count,
            completed_at=job.completed_at,
            created_at=job.created_at,
            updated_at=job.updated_at,
            is_deleted=job.is_deleted,
        )
