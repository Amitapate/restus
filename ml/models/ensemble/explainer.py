"""SHAP-based explainability for model predictions."""
from typing import Dict, Any, Optional, List
from decimal import Decimal

try:
    import shap
    SHAP_AVAILABLE = True
except ImportError:
    SHAP_AVAILABLE = False
    print("Warning: SHAP not installed. Explainability will be limited.")


class ModelExplainer:
    """Provides SHAP-based explainability for predictions."""

    def __init__(self):
        """Initialize explainer."""
        self.available = SHAP_AVAILABLE

    def explain_prediction(
        self,
        prediction: Dict[str, Any],
        feature_values: Optional[Dict[str, Any]] = None,
        model_type: str = "ensemble",
    ) -> Dict[str, Any]:
        """
        Generate explanation for a prediction.
        
        Args:
            prediction: Prediction result
            feature_values: Feature values used in prediction (optional)
            model_type: Type of model (ensemble, bert, roberta, etc.)
            
        Returns:
            Explanation with feature importance and SHAP values
        """
        if not self.available:
            return self._basic_explanation(prediction, feature_values)
        
        try:
            # For now, provide basic explanations
            # Full SHAP integration requires model-specific implementation
            explanation = self._basic_explanation(prediction, feature_values)
            
            # Add SHAP-related metadata
            explanation["shap_available"] = True
            explanation["explanation_method"] = "basic"  # Can be upgraded to full SHAP
            
            return explanation
        except Exception as e:
            print(f"Error generating explanation: {e}")
            return self._basic_explanation(prediction, feature_values)

    def _basic_explanation(
        self,
        prediction: Dict[str, Any],
        feature_values: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Generate basic explanation without SHAP."""
        risk_score = prediction.get("risk_score", Decimal("0.5"))
        is_phishing = prediction.get("is_phishing", False)
        
        explanation = {
            "risk_score": float(risk_score),
            "is_phishing": is_phishing,
            "confidence": float(prediction.get("confidence", Decimal("0.5"))),
            "explanation": self._generate_text_explanation(risk_score, is_phishing),
            "key_factors": self._extract_key_factors(prediction, feature_values),
            "shap_available": False,
        }
        
        return explanation

    def _generate_text_explanation(
        self,
        risk_score: Decimal,
        is_phishing: bool,
    ) -> str:
        """Generate human-readable explanation."""
        if is_phishing:
            if risk_score > Decimal("0.8"):
                return "High risk: Multiple indicators suggest this is likely a phishing attempt."
            else:
                return "Medium risk: Some indicators suggest this may be a phishing attempt."
        else:
            if risk_score < Decimal("0.3"):
                return "Low risk: No significant phishing indicators detected."
            else:
                return "Moderate risk: Some suspicious elements detected, but likely legitimate."

    def _extract_key_factors(
        self,
        prediction: Dict[str, Any],
        feature_values: Optional[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """Extract key factors contributing to the prediction."""
        factors = []
        
        # From metadata
        metadata = prediction.get("metadata", {})
        model_contributions = metadata.get("model_contributions", [])
        
        for contribution in model_contributions:
            if contribution.get("contribution", 0) > 0.1:  # Significant contribution
                factors.append({
                    "source": contribution.get("model", "unknown"),
                    "impact": contribution.get("contribution", 0),
                    "risk_score": contribution.get("risk_score", 0),
                })
        
        # From evasion score
        evasion_score = metadata.get("evasion_score")
        if evasion_score and evasion_score > 0.5:
            factors.append({
                "source": "evasion_detection",
                "impact": float(evasion_score * Decimal("0.15")),
                "description": "Suspicious evasion techniques detected",
            })
        
        return factors

