"""Analysis model."""
from sqlalchemy import Column, String, Boolean, Integer, DateTime, ForeignKey, JSON, Numeric, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid

from backend.app.db.base import Base


class Analysis(Base):
    """Analysis table model."""

    __tablename__ = "analyses"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    url_id = Column(
        UUID(as_uuid=True), ForeignKey("urls.id", ondelete="CASCADE"), nullable=False, index=True
    )
    model_version_id = Column(UUID(as_uuid=True), ForeignKey("model_versions.id"), index=True)
    analysis_type = Column(String(50), nullable=False)  # text, visual, graph, ensemble
    risk_score = Column(Numeric(5, 4), nullable=False, index=True)
    confidence = Column(Numeric(5, 4))
    is_phishing = Column(Boolean, nullable=False, index=True)
    prediction_metadata = Column(JSON)
    shap_values = Column(JSON)  # SHAP explainability values
    evasion_score = Column(Numeric(5, 4))
    processing_time_ms = Column(Integer)
    status = Column(String(20), default="completed", nullable=False)
    error_message = Column(Text)
    created_at = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )

    # Relationships
    url = relationship("URL", backref="analyses")
    model_version = relationship("ModelVersion", backref="analyses")

    def __repr__(self):
        return f"<Analysis(id={self.id}, url_id={self.url_id}, risk_score={self.risk_score}, is_phishing={self.is_phishing})>"

