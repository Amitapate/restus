"""Ensemble decision engine for combining multiple model predictions."""
from typing import Dict, Any, List, Optional
from decimal import Decimal
import numpy as np


class EnsembleDecisionEngine:
    """Combines predictions from multiple models with weighted voting."""

    def __init__(self):
        """Initialize ensemble engine with default weights."""
        # Model weights (can be tuned)
        self.model_weights = {
            "bert": Decimal("0.25"),
            "roberta": Decimal("0.25"),
            "visual": Decimal("0.20"),
            "graph": Decimal("0.15"),
            "evasion": Decimal("0.15"),  # Evasion score is important
        }

    def combine_predictions(
        self,
        predictions: List[Dict[str, Any]],
        evasion_score: Optional[Decimal] = None,
    ) -> Dict[str, Any]:
        """
        Combine predictions from multiple models.
        
        Args:
            predictions: List of prediction dicts from different models
            evasion_score: Evasion score from evasion detector
            
        Returns:
            Combined prediction with ensemble risk_score, confidence, etc.
        """
        if not predictions:
            return {
                "risk_score": Decimal("0.5"),
                "confidence": Decimal("0.0"),
                "is_phishing": False,
                "metadata": {"error": "No predictions provided"},
            }
        
        # Extract weighted scores
        weighted_scores = []
        confidences = []
        model_contributions = []
        
        for pred in predictions:
            model_name = pred.get("metadata", {}).get("model", "unknown").lower()
            weight = self.model_weights.get(model_name, Decimal("0.1"))
            
            risk_score = Decimal(str(pred.get("risk_score", 0.5)))
            confidence = Decimal(str(pred.get("confidence", 0.5)))
            
            weighted_score = risk_score * weight
            weighted_scores.append(weighted_score)
            confidences.append(confidence)
            
            model_contributions.append({
                "model": model_name,
                "risk_score": float(risk_score),
                "confidence": float(confidence),
                "weight": float(weight),
                "contribution": float(weighted_score),
            })
        
        # Add evasion score if provided
        if evasion_score is not None:
            weight = self.model_weights.get("evasion", Decimal("0.15"))
            weighted_scores.append(evasion_score * weight)
            model_contributions.append({
                "model": "evasion_detector",
                "risk_score": float(evasion_score),
                "confidence": 1.0,
                "weight": float(weight),
                "contribution": float(evasion_score * weight),
            })
        
        # Calculate ensemble risk score
        total_weight = sum(self.model_weights.values()) if evasion_score is None else sum(self.model_weights.values())
        ensemble_score = sum(weighted_scores) / total_weight if total_weight > 0 else Decimal("0.5")
        
        # Confidence is average of model confidences
        avg_confidence = sum(confidences) / len(confidences) if confidences else Decimal("0.5")
        
        # Decision threshold
        is_phishing = ensemble_score > Decimal("0.6")
        
        # If evasion score is high, boost the risk
        if evasion_score and evasion_score > Decimal("0.7"):
            ensemble_score = min(ensemble_score * Decimal("1.2"), Decimal("1.0"))
            is_phishing = True
        
        return {
            "risk_score": ensemble_score,
            "confidence": avg_confidence,
            "is_phishing": is_phishing,
            "metadata": {
                "ensemble": True,
                "num_models": len(predictions),
                "model_contributions": model_contributions,
                "evasion_score": float(evasion_score) if evasion_score else None,
            },
        }

    def set_model_weights(self, weights: Dict[str, Decimal]) -> None:
        """Update model weights."""
        self.model_weights.update(weights)

