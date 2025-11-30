"""Model version model."""
from sqlalchemy import Column, String, Boolean, DateTime, JSON, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid

from backend.app.db.base import Base


class ModelVersion(Base):
    """Model version table model."""

    __tablename__ = "model_versions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    model_name = Column(String(100), nullable=False, index=True)
    version = Column(String(50), nullable=False)
    mlflow_run_id = Column(String(100))
    model_path = Column(Text)
    training_data_hash = Column(String(64))
    hyperparameters = Column(JSON)
    metrics = Column(JSON)
    feature_schema = Column(JSON)
    is_active = Column(Boolean, default=False, nullable=False, index=True)
    deployed_at = Column(DateTime(timezone=True))
    created_at = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    def __repr__(self):
        return f"<ModelVersion(id={self.id}, model_name='{self.model_name}', version='{self.version}')>"

