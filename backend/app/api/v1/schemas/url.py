"""URL analysis schemas."""
from pydantic import BaseModel, HttpUrl, Field
from typing import Optional
from datetime import datetime
from uuid import UUID
from decimal import Decimal


class URLSubmit(BaseModel):
    """URL submission schema."""
    url: HttpUrl
    submission_method: Optional[str] = Field(default="api", description="api, web, email, integration")


class AnalysisResult(BaseModel):
    """Analysis result schema."""
    id: UUID
    url_id: UUID
    analysis_type: str
    risk_score: Decimal
    confidence: Optional[Decimal]
    is_phishing: bool
    evasion_score: Optional[Decimal]
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class URLAnalysis(BaseModel):
    """Complete URL analysis response."""
    url_id: UUID
    url: str
    domain: Optional[str]
    risk_score: Decimal
    confidence: Optional[Decimal]
    is_phishing: bool
    evasion_score: Optional[Decimal]
    explanation: Optional[dict] = None
    analyses: list[AnalysisResult]
    created_at: datetime

    class Config:
        from_attributes = True

