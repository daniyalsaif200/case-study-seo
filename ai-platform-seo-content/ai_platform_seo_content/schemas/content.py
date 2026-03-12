from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

from database_common.sql_database.base_pydantic import BasePydantic


class JobStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class SerpResultSchema(BaseModel):
    rank: int
    url: str
    title: str
    snippet: Optional[str] = None
    domain: Optional[str] = None


class InternalLinkSuggestion(BaseModel):
    anchor_text: str
    target_page: str
    context: Optional[str] = None


class ExternalLinkSuggestion(BaseModel):
    anchor_text: str
    target_url: str
    domain: str
    context: str
    credibility_reason: str


class KeywordAnalysis(BaseModel):
    primary_keywords: List[str]
    secondary_keywords: List[str]
    keyword_density: Dict[str, float]
    search_volume: Optional[Dict[str, int]] = None


class ContentOutline(BaseModel):
    h1: str
    sections: List[Dict[str, Any]]  # Each section has h2, h3s, and content points


class QualityMetrics(BaseModel):
    quality_score: float = Field(..., ge=0, le=100)
    seo_score: float = Field(..., ge=0, le=100)
    readability_score: float = Field(..., ge=0, le=100)
    word_count: int
    keyword_optimization: bool
    header_structure_valid: bool


class ContentGenerationRequest(BaseModel):
    topic: str = Field(..., min_length=5, max_length=500)
    target_word_count: int = Field(default=1500, ge=500, le=5000)
    language: str = Field(default="en", pattern="^[a-z]{2}$")

    @validator("topic")
    def validate_topic(cls, v):
        if not v.strip():
            raise ValueError("Topic cannot be empty")
        return v.strip()


class ContentGenerationResponse(BasePydantic):
    id: int
    topic: str
    target_word_count: int
    language: str
    status: JobStatus

    # Generated Content
    title: Optional[str] = None
    meta_description: Optional[str] = None
    content: Optional[str] = None
    outline: Optional[ContentOutline] = None

    # SEO Data
    keywords_analysis: Optional[KeywordAnalysis] = None
    internal_links: Optional[List[InternalLinkSuggestion]] = None
    external_links: Optional[List[ExternalLinkSuggestion]] = None

    # Quality Metrics
    quality_metrics: Optional[QualityMetrics] = None

    # Job Management
    error_message: Optional[str] = None
    retry_count: int = 0
    completed_at: Optional[datetime] = None


class ContentGenerationJobUpdate(BaseModel):
    status: Optional[JobStatus] = None
    title: Optional[str] = None
    meta_description: Optional[str] = None
    content: Optional[str] = None
    outline: Optional[Dict[str, Any]] = None
    keywords_analysis: Optional[Dict[str, Any]] = None
    internal_links: Optional[List[Dict[str, Any]]] = None
    external_links: Optional[List[Dict[str, Any]]] = None
    quality_score: Optional[float] = None
    seo_score: Optional[float] = None
    readability_score: Optional[float] = None
    error_message: Optional[str] = None


class JobListResponse(BaseModel):
    jobs: List[ContentGenerationResponse]
    total: int
    page: int
    page_size: int


class ContentValidationResult(BaseModel):
    is_valid: bool
    issues: List[str]
    suggestions: List[str]
    seo_compliance: Dict[str, bool]
