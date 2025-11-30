"""ML service for orchestrating all ML model predictions."""
from typing import Dict, Any, Optional
from decimal import Decimal

from ml.models.text.bert import BERTTextModel
from ml.models.text.roberta import RoBERTaTextModel
from ml.models.adversarial.evasion_detector import EvasionDetector
from ml.models.ensemble.decision_engine import EnsembleDecisionEngine
from ml.models.ensemble.explainer import ModelExplainer
from ml.feature_engineering.url_features import URLFeatureExtractor
from backend.app.services.url_analyzer import AdvancedURLAnalyzer


class MLService:
    """Service for ML model inference."""

    def __init__(self):
        """Initialize ML models."""
        # Initialize models (lazy loading)
        self.bert_model: Optional[BERTTextModel] = None
        self.roberta_model: Optional[RoBERTaTextModel] = None
        self.evasion_detector = EvasionDetector()
        self.ensemble_engine = EnsembleDecisionEngine()
        self.explainer = ModelExplainer()
        self.url_feature_extractor = URLFeatureExtractor()
        
        # Load models on first use (lazy loading)
        self._models_loaded = False

    def _load_models(self):
        """Lazy load ML models."""
        if self._models_loaded:
            return
        
        try:
            # Try to load trained BERT model first (from training pipeline)
            trained_model_path = "models/bert/best_model"
            import os
            if os.path.exists(trained_model_path):
                print(f"Loading trained BERT model from {trained_model_path}")
                self.bert_model = BERTTextModel(use_pipeline=False)
                self.bert_model.load(model_path=trained_model_path)
            else:
                # Use pretrained HuggingFace model (recommended)
                print("Loading pretrained BERT model from HuggingFace Hub...")
                # Use the best phishing detection model
                self.bert_model = BERTTextModel(
                    model_name="phishing-bert",  # ealvaradob/bert-finetuned-phishing
                    use_pipeline=True
                )
                self.bert_model.load()
        except Exception as e:
            print(f"Warning: Could not load BERT model: {e}")
            print("Trying fallback model...")
            try:
                # Fallback to URL classifier
                self.bert_model = BERTTextModel(
                    model_name="url-classifier",
                    use_pipeline=True
                )
                self.bert_model.load()
            except Exception as e2:
                print(f"Warning: Could not load fallback BERT model: {e2}")
                self.bert_model = None
        
        try:
            # Load RoBERTa
            self.roberta_model = RoBERTaTextModel()
            self.roberta_model.load()
        except Exception as e:
            print(f"Warning: Could not load RoBERTa model: {e}")
            self.roberta_model = None
        
        self._models_loaded = True

    def analyze_url(
        self,
        url: str,
        text_content: Optional[str] = None,
        html_content: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Perform comprehensive ML-based URL analysis.
        
        Args:
            url: URL to analyze
            text_content: Optional text content from the page
            html_content: Optional HTML content for visual/DOM analysis
            
        Returns:
            Complete analysis result with risk_score, confidence, is_phishing, etc.
        """
        # Load models
        self._load_models()
        
        predictions = []
        
        # 1. Extract URL features
        url_features = self.url_feature_extractor.extract_url_features(url)
        
        # 1.5. Advanced URL analysis (domain, path, query)
        advanced_analysis = AdvancedURLAnalyzer.comprehensive_analysis(url)
        
        # 2. Text analysis with BERT
        if self.bert_model:
            text_for_analysis = text_content or url  # Use URL if no text provided
            bert_pred = self.bert_model.predict(text_for_analysis)
            bert_pred["metadata"]["model"] = "BERT"
            predictions.append(bert_pred)
        
        # 3. Text analysis with RoBERTa
        if self.roberta_model:
            text_for_analysis = text_content or url
            roberta_pred = self.roberta_model.predict(text_for_analysis)
            roberta_pred["metadata"]["model"] = "RoBERTa"
            predictions.append(roberta_pred)
        
        # 4. Evasion detection
        evasion_result = self.evasion_detector.calculate_evasion_score(url, text_content or "")
        evasion_score = evasion_result["evasion_score"]
        
        # 5. Basic heuristic analysis (using URL features and advanced analysis)
        heuristic_score = self._heuristic_analysis(url_features, advanced_analysis)
        heuristic_pred = {
            "risk_score": heuristic_score,
            "confidence": Decimal("0.6"),
            "is_phishing": heuristic_score > Decimal("0.7"),
            "metadata": {
                "model": "heuristic",
                "method": "url_features_advanced",
                "advanced_analysis": advanced_analysis,
            },
        }
        predictions.append(heuristic_pred)
        
        # 6. Combine predictions with ensemble
        ensemble_result = self.ensemble_engine.combine_predictions(
            predictions,
            evasion_score=evasion_score,
        )
        
        # 7. Generate explanation
        explanation = self.explainer.explain_prediction(
            ensemble_result,
            feature_values=url_features,
            model_type="ensemble",
        )
        
        # Build final result
        result = {
            "risk_score": ensemble_result["risk_score"],
            "confidence": ensemble_result["confidence"],
            "is_phishing": ensemble_result["is_phishing"],
            "evasion_score": evasion_score,
            "explanation": explanation,
            "model_predictions": {
                "bert": predictions[0] if len(predictions) > 0 and predictions[0].get("metadata", {}).get("model") == "BERT" else None,
                "roberta": predictions[1] if len(predictions) > 1 and predictions[1].get("metadata", {}).get("model") == "RoBERTa" else None,
                "heuristic": heuristic_pred,
            },
            "evasion_details": evasion_result["breakdown"],
            "url_features": url_features,
            "metadata": ensemble_result["metadata"],
        }
        
        return result

    def _heuristic_analysis(
        self,
        url_features: Dict[str, Any],
        advanced_analysis: Optional[Dict[str, Any]] = None,
    ) -> Decimal:
        """Perform heuristic analysis based on URL features and advanced analysis."""
        risk_score = Decimal("0.3")  # Base risk
        
        # High entropy is suspicious
        if url_features.get("entropy", 0) > 4.0:
            risk_score += Decimal("0.1")
        
        # IP address instead of domain
        if url_features.get("has_ip_address", 0) == 1:
            risk_score += Decimal("0.2")
        
        # Shortened domain
        if url_features.get("has_shortened_domain", 0) == 1:
            risk_score += Decimal("0.15")
        
        # Many suspicious keywords
        if url_features.get("suspicious_keywords", 0) > 3:
            risk_score += Decimal("0.1")
        
        # HTTP instead of HTTPS
        if url_features.get("has_http", 0) == 1 and url_features.get("has_https", 0) == 0:
            risk_score += Decimal("0.05")
        
        # Long URLs
        if url_features.get("url_length", 0) > 100:
            risk_score += Decimal("0.05")
        
        # Add advanced analysis risk
        if advanced_analysis:
            combined_risk = Decimal(str(advanced_analysis.get("combined_risk_score", 0)))
            risk_score = max(risk_score, combined_risk * Decimal("0.5"))  # Weight advanced analysis
        
        # Cap at 1.0
        return min(risk_score, Decimal("1.0"))

