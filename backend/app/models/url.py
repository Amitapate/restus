"""URL model."""
from sqlalchemy import Column, String, Text, Integer, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid

from backend.app.db.base import Base


class URL(Base):
    """URL table model."""

    __tablename__ = "urls"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    url = Column(Text, nullable=False)
    url_hash = Column(String(64), unique=True, nullable=False, index=True)
    domain_id = Column(UUID(as_uuid=True), ForeignKey("domains.id"), index=True)
    scheme = Column(String(10))  # http, https
    path = Column(Text)
    query_params = Column(JSON)
    fragment = Column(Text)
    submission_method = Column(String(20))  # api, web, email, integration
    submitted_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    created_at = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )
    first_seen_at = Column(DateTime(timezone=True))
    last_seen_at = Column(DateTime(timezone=True))
    access_count = Column(Integer, default=1, nullable=False)

    # Relationships
    domain = relationship("Domain", backref="urls")
    submitter = relationship("User", backref="submitted_urls")

    def __repr__(self):
        return f"<URL(id={self.id}, url_hash='{self.url_hash[:8]}...')>"

