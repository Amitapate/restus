"""Feedback model for user feedback on analysis results."""
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid

from backend.app.db.base import Base


class Feedback(Base):
    """User feedback on analysis results."""

    __tablename__ = "feedback"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    analysis_id = Column(
        UUID(as_uuid=True), ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id = Column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    feedback_type = Column(String(20), nullable=False)  # false_positive, false_negative, correct, other
    is_correct = Column(Boolean, nullable=False)  # True if prediction was correct, False otherwise
    comment = Column(Text)
    created_at = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )

    # Relationships
    analysis = relationship("Analysis", backref="feedback")
    user = relationship("User", backref="feedback")

    def __repr__(self):
        return f"<Feedback(id={self.id}, analysis_id={self.analysis_id}, feedback_type='{self.feedback_type}')>"

