"""BERT model for text analysis using Hugging Face pretrained models."""
from typing import Dict, Any, Optional
from decimal import Decimal

try:
    import torch
    from transformers import (
        BertTokenizer, 
        BertForSequenceClassification,
        AutoTokenizer,
        AutoModelForSequenceClassification,
        pipeline
    )
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    torch = None

from ml.models.base import TextModel


class BERTTextModel(TextModel):
    """BERT-based text classification model for phishing detection."""

    # Available pretrained phishing detection models
    PRETRAINED_MODELS = {
        "phishing-bert": "ealvaradob/bert-finetuned-phishing",
        "phishing-distilbert": "cybersectony/phishing-email-detection-distilbert_v2.1",
        "url-classifier": "obaidtambo/url_classifier",
        "default": "ealvaradob/bert-finetuned-phishing",  # Default to best phishing model
    }

    def __init__(self, model_name: str = "default", use_pipeline: bool = True):
        """
        Initialize BERT model.
        
        Args:
            model_name: Model name key or HuggingFace model path
                - "phishing-bert": ealvaradob/bert-finetuned-phishing
                - "phishing-distilbert": cybersectony/phishing-email-detection-distilbert_v2.1
                - "url-classifier": obaidtambo/url_classifier
                - "default": Uses phishing-bert
                - Or any HuggingFace model path
            use_pipeline: If True, use HuggingFace pipeline (easier, recommended)
        """
        self.use_pipeline = use_pipeline
        self.pipeline = None
        
        # Resolve model name
        if model_name in self.PRETRAINED_MODELS:
            self.model_name = self.PRETRAINED_MODELS[model_name]
        else:
            self.model_name = model_name
        
        self.tokenizer = None
        self.model = None
        self.device = torch.device("cuda" if torch and torch.cuda.is_available() else "cpu") if torch else None
        self._loaded = False

    def load(self, model_path: Optional[str] = None) -> None:
        """Load BERT model and tokenizer."""
        if not TRANSFORMERS_AVAILABLE:
            self._loaded = False
            return
        
        try:
            # Use model_path if provided, otherwise use self.model_name
            model_to_load = model_path if model_path else self.model_name
            
            if self.use_pipeline:
                # Use HuggingFace pipeline (easiest way)
                print(f"Loading pretrained model via pipeline: {model_to_load}")
                try:
                    # Try text-classification pipeline first
                    self.pipeline = pipeline(
                        "text-classification",
                        model=model_to_load,
                        device=0 if torch and torch.cuda.is_available() else -1,
                        top_k=None  # Return all scores (replaces return_all_scores)
                    )
                    self._loaded = True
                    print(f"Loaded model: {model_to_load} using pipeline")
                    return
                except Exception as pipeline_error:
                    print(f"Pipeline failed, trying direct loading: {str(pipeline_error)}")
                    # Fall back to direct model loading
                    self.use_pipeline = False
            
            # Direct model loading (fallback or if use_pipeline=False)
            if model_path:
                # Local path
                self.tokenizer = AutoTokenizer.from_pretrained(model_path)
                self.model = AutoModelForSequenceClassification.from_pretrained(model_path)
            else:
                # HuggingFace Hub model
                self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
                self.model = AutoModelForSequenceClassification.from_pretrained(self.model_name)
            
            self.model.to(self.device)
            self.model.eval()
            self._loaded = True
            print(f"Loaded model: {self.model_name}")
        except Exception as e:
            print(f"Warning: Could not load BERT model: {str(e)}")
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
            text: Input text/URL to analyze
            
        Returns:
            dict with risk_score, confidence, is_phishing, metadata
        """
        if not self._loaded:
            # Fallback to basic heuristics if model not loaded
            return self._fallback_predict(text)
        
        try:
            if self.use_pipeline and self.pipeline:
                # Use HuggingFace pipeline (easiest)
                results = self.pipeline(text)
                
                # Parse pipeline results
                # Results format: [[{'label': 'LABEL', 'score': 0.XX}, ...]] (nested list)
                # Or: [{'label': 'LABEL', 'score': 0.XX}, ...] (flat list)
                if isinstance(results, list) and len(results) > 0:
                    # Handle nested list format
                    if isinstance(results[0], list):
                        result_items = results[0]
                    else:
                        result_items = results
                    
                    # Get all scores
                    scores = {}
                    for result in result_items:
                        if isinstance(result, dict):
                            label = result.get('label', '').lower()
                            score = result.get('score', 0.0)
                            scores[label] = score
                    
                    # Determine phishing probability
                    # Different models use different label names
                    phishing_prob = 0.0
                    legitimate_prob = 0.0
                    
                    # Map labels to phishing/legitimate based on common patterns
                    for label, score in scores.items():
                        label_lower = label.lower()
                        # Phishing indicators
                        if any(word in label_lower for word in ['phishing', 'malicious', 'bad', 'spam', 'fraud']):
                            phishing_prob = max(phishing_prob, score)
                        # Legitimate indicators
                        elif any(word in label_lower for word in ['legitimate', 'benign', 'good', 'safe', 'clean', 'ham']):
                            legitimate_prob = max(legitimate_prob, score)
                        # Numeric labels (binary: 0=legitimate, 1=phishing)
                        elif label == '1' or label_lower == 'label_1':
                            phishing_prob = max(phishing_prob, score)
                        elif label == '0' or label_lower == 'label_0':
                            legitimate_prob = max(legitimate_prob, score)
                    
                    # Handle multi-class models (e.g., DistilBERT with LABEL_0-3)
                    # For models without clear labels, use heuristics based on scores
                    if phishing_prob == 0.0 and legitimate_prob == 0.0:
                        # Check if this is a multi-class model (LABEL_X format)
                        label_keys = list(scores.keys())
                        if any('label_' in k.lower() for k in label_keys):
                            # Multi-class model - need to determine which labels are phishing
                            # For now, use highest score as prediction
                            # This is model-specific and may need adjustment
                            sorted_items = sorted(scores.items(), key=lambda x: x[1], reverse=True)
                            top_label, top_score = sorted_items[0]
                            
                            # Heuristic: For DistilBERT, LABEL_3 and LABEL_2 might be phishing-related
                            # LABEL_0 and LABEL_1 might be legitimate
                            # This is a guess and should be verified with model documentation
                            label_num = None
                            try:
                                # Extract number from LABEL_X
                                import re
                                match = re.search(r'label[_\s]*(\d+)', top_label.lower())
                                if match:
                                    label_num = int(match.group(1))
                            except:
                                pass
                            
                            # Default: assume higher label numbers are more suspicious
                            # Adjust based on actual model behavior
                            if label_num is not None:
                                # For 4-class: assume LABEL_2, LABEL_3 are more suspicious
                                if label_num >= 2:
                                    phishing_prob = top_score
                                    # Sum other suspicious labels
                                    for label, score in scores.items():
                                        try:
                                            match = re.search(r'label[_\s]*(\d+)', label.lower())
                                            if match and int(match.group(1)) >= 2:
                                                phishing_prob = max(phishing_prob, score)
                                        except:
                                            pass
                                    # Legitimate probability from safe labels
                                    for label, score in scores.items():
                                        try:
                                            match = re.search(r'label[_\s]*(\d+)', label.lower())
                                            if match and int(match.group(1)) < 2:
                                                legitimate_prob = max(legitimate_prob, score)
                                        except:
                                            pass
                                else:
                                    legitimate_prob = top_score
                            else:
                                # Fallback: use top score
                                phishing_prob = top_score if top_score > 0.5 else 0.0
                                legitimate_prob = 1.0 - phishing_prob
                        else:
                            # Binary classification without clear labels
                            sorted_scores = sorted(scores.values(), reverse=True)
                            if len(sorted_scores) >= 2:
                                # Assume second class is opposite of first
                                phishing_prob = sorted_scores[1] if sorted_scores[0] < 0.8 else sorted_scores[0]
                                legitimate_prob = sorted_scores[0] if sorted_scores[0] < 0.8 else sorted_scores[1]
                            else:
                                # Single score - ambiguous
                                phishing_prob = sorted_scores[0] if sorted_scores[0] > 0.5 else 0.0
                                legitimate_prob = 1.0 - phishing_prob
                    
                    # Normalize probabilities
                    total = phishing_prob + legitimate_prob
                    if total > 0:
                        # Normalize to sum to 1.0
                        phishing_prob = phishing_prob / total
                        legitimate_prob = legitimate_prob / total
                    else:
                        # Fallback: equal probability
                        phishing_prob = 0.5
                        legitimate_prob = 0.5
                    
                    risk_score = Decimal(str(phishing_prob))
                    confidence = Decimal(str(max(phishing_prob, legitimate_prob)))
                    is_phishing = phishing_prob > 0.5
                    
                    return {
                        "risk_score": risk_score,
                        "confidence": confidence,
                        "is_phishing": is_phishing,
                        "metadata": {
                            "model": self.model_name,
                            "method": "pipeline",
                            "probabilities": {
                                "legitimate": float(legitimate_prob),
                                "phishing": float(phishing_prob),
                            },
                            "raw_scores": scores,
                        },
                    }
                else:
                    # Fallback if pipeline returns unexpected format
                    return self._fallback_predict(text)
            
            # Direct model prediction (fallback)
            inputs = self.preprocess_text(text)
            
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
                        "model": self.model_name,
                        "method": "direct",
                        "probabilities": {
                            "legitimate": float(probs[0][0]),
                            "phishing": phishing_prob,
                        },
                    },
                }
        except Exception as e:
            print(f"Error in BERT prediction: {e}")
            import traceback
            traceback.print_exc()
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
                "model": "BERT (fallback)",
                "method": "keyword_heuristics",
            },
        }

    def get_model_name(self) -> str:
        """Get model name."""
        return self.model_name.split("/")[-1] if "/" in self.model_name else self.model_name

