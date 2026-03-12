from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, JSON, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from enum import Enum

Base = declarative_base()


class JobStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ContentGenerationJob(Base):
    __tablename__ = "content_generation_jobs"

    id = Column(Integer, primary_key=True, index=True)
    topic = Column(String(500), nullable=False, index=True)
    target_word_count = Column(Integer, default=1500)
    language = Column(String(10), default="en")
    status = Column(String(20), default=JobStatus.PENDING, index=True)

    # SERP Analysis Data
    serp_data = Column(JSON, nullable=True)
    keywords_analysis = Column(JSON, nullable=True)

    # Generated Content
    title = Column(String(200), nullable=True)
    meta_description = Column(String(300), nullable=True)
    content = Column(Text, nullable=True)
    outline = Column(JSON, nullable=True)

    # SEO Metadata
    primary_keywords = Column(JSON, nullable=True)
    secondary_keywords = Column(JSON, nullable=True)
    internal_links = Column(JSON, nullable=True)
    external_links = Column(JSON, nullable=True)

    # Quality Metrics
    quality_score = Column(Float, nullable=True)
    seo_score = Column(Float, nullable=True)
    readability_score = Column(Float, nullable=True)

    # Error handling
    error_message = Column(Text, nullable=True)
    retry_count = Column(Integer, default=0)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    is_deleted = Column(Boolean, default=False)


class SerpResult(Base):
    __tablename__ = "serp_results"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, nullable=False, index=True)
    query = Column(String(500), nullable=False)
    rank = Column(Integer, nullable=False)
    url = Column(String(1000), nullable=False)
    title = Column(String(500), nullable=False)
    snippet = Column(Text, nullable=True)
    domain = Column(String(200), nullable=True)

    # Analysis results
    content_themes = Column(JSON, nullable=True)
    keywords_found = Column(JSON, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    is_deleted = Column(Boolean, default=False)
