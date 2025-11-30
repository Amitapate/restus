"""Base classes for ML models."""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from decimal import Decimal
import torch


class BaseModel(ABC):
    """Base class for all ML models."""

    @abstractmethod
    def load(self, model_path: str) -> None:
        """Load model from path."""
        pass

    @abstractmethod
    def predict(self, input_data: Any) -> Dict[str, Any]:
        """
        Make prediction.
        
        Returns:
            dict with keys: risk_score, confidence, is_phishing, metadata
        """
        pass

    @abstractmethod
    def get_model_name(self) -> str:
        """Get model name."""
        pass


class TextModel(BaseModel):
    """Base class for text-based models."""

    @abstractmethod
    def preprocess_text(self, text: str) -> Any:
        """Preprocess text input."""
        pass


class VisualModel(BaseModel):
    """Base class for visual-based models."""

    @abstractmethod
    def preprocess_image(self, image: Any) -> torch.Tensor:
        """Preprocess image input."""
        pass

