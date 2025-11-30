"""RoBERTa model for text analysis."""
from typing import Dict, Any, Optional
from decimal import Decimal

try:
    import torch
    from transformers import RobertaTokenizer, RobertaForSequenceClassification
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    torch = None

from ml.models.base import TextModel


class RoBERTaTextModel(TextModel):
    """RoBERTa-based text classification model for phishing detection."""

    def __init__(self, model_name: str = "roberta-base"):
        """Initialize RoBERTa model."""
        self.model_name = model_name
        self.tokenizer = None
        self.model = None
        self.device = torch.device("cuda" if torch and torch.cuda.is_available() else "cpu") if torch else None
        self._loaded = False

    def load(self, model_path: Optional[str] = None) -> None:
        """Load RoBERTa model and tokenizer."""
        if not TRANSFORMERS_AVAILABLE:
            self._loaded = False
            return
        
        try:
            if model_path:
                self.tokenizer = RobertaTokenizer.from_pretrained(model_path)
                self.model = RobertaForSequenceClassification.from_pretrained(model_path)
            else:
                # Use pretrained model (can be fine-tuned later)
                self.tokenizer = RobertaTokenizer.from_pretrained(self.model_name)
                self.model = RobertaForSequenceClassification.from_pretrained(
                    self.model_name,
                    num_labels=2,  # phishing vs legitimate
                )
            
            self.model.to(self.device)
            self.model.eval()
            self._loaded = True
        except Exception as e:
            print(f"Warning: Could not load RoBERTa model: {e}")
            print("Using placeholder model for development")
            self._loaded = False

    def preprocess_text(self, text: str, max_length: int = 512):
        """Tokenize and preprocess text."""
        if not TRANSFORMERS_AVAILABLE or not self.tokenizer:
            raise ValueError("Model not loaded. Install transformers and call load() first.")
        
        encoding = self.tokenizer(
            text,
            truncation=True,
            padding="max_length",
            max_length=max_length,
            return_tensors="pt",
        )
        return {k: v.to(self.device) for k, v in encoding.items()}

    def predict(self, text: str) -> Dict[str, Any]:
        """
        Predict if text is phishing.
        
        Args:
            text: Input text to analyze
            
        Returns:
            dict with risk_score, confidence, is_phishing, metadata
        """
        if not self._loaded:
            # Fallback to basic heuristics if model not loaded
            return self._fallback_predict(text)
        
        try:
            # Preprocess
            inputs = self.preprocess_text(text)
            
            # Predict
            with torch.no_grad():
                outputs = self.model(**inputs)
                logits = outputs.logits
                probs = torch.softmax(logits, dim=-1)
                
                # Get phishing probability (assuming class 1 is phishing)
                phishing_prob = float(probs[0][1])
                
                risk_score = Decimal(str(phishing_prob))
                confidence = Decimal(str(float(torch.max(probs))))
                is_phishing = phishing_prob > 0.5
                
                return {
                    "risk_score": risk_score,
                    "confidence": confidence,
                    "is_phishing": is_phishing,
                    "metadata": {
                        "model": "RoBERTa",
                        "probabilities": {
                            "legitimate": float(probs[0][0]),
                            "phishing": phishing_prob,
                        },
                    },
                }
        except Exception as e:
            print(f"Error in RoBERTa prediction: {e}")
            return self._fallback_predict(text)

    def _fallback_predict(self, text: str) -> Dict[str, Any]:
        """Fallback prediction using simple heuristics."""
        text_lower = text.lower()
        suspicious_keywords = [
            "verify", "update", "suspended", "locked", "expired",
            "urgent", "immediate", "click here", "download now"
        ]
        
        keyword_count = sum(1 for keyword in suspicious_keywords if keyword in text_lower)
        risk_score = min(Decimal("0.3") + Decimal(str(keyword_count * 0.1)), Decimal("1.0"))
        
        return {
            "risk_score": risk_score,
            "confidence": Decimal("0.5"),
            "is_phishing": risk_score > Decimal("0.7"),
            "metadata": {
                "model": "RoBERTa (fallback)",
                "method": "keyword_heuristics",
            },
        }

    def get_model_name(self) -> str:
        """Get model name."""
        return "RoBERTa"

