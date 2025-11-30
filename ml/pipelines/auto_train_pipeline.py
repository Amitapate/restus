"""Automatic training pipeline for BERT models using Kaggle datasets."""
import os
import json
import schedule
import time
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime
import logging

from ml.models.text.bert_trainer import BERTTrainer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AutoTrainingPipeline:
    """Automatic training pipeline that trains models from Kaggle datasets."""
    
    def __init__(
        self,
        model_output_dir: str = "models/bert",
        checkpoint_dir: str = "models/checkpoints",
        kaggle_datasets: Optional[List[str]] = None,
        retrain_interval_hours: int = 24,
        min_improvement_threshold: float = 0.01
    ):
        """
        Initialize automatic training pipeline.
        
        Args:
            model_output_dir: Directory to save trained models
            checkpoint_dir: Directory to save training checkpoints
            kaggle_datasets: List of Kaggle dataset identifiers
            retrain_interval_hours: Hours between automatic retraining
            min_improvement_threshold: Minimum F1 improvement to update model
        """
        self.model_output_dir = Path(model_output_dir)
        self.checkpoint_dir = Path(checkpoint_dir)
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
        
        self.kaggle_datasets = kaggle_datasets or [
            'abhijitbiswas01/phishing-url-dataset',
            'daspartho/phishing-url-detection-dataset',
        ]
        
        self.retrain_interval_hours = retrain_interval_hours
        self.min_improvement_threshold = min_improvement_threshold
        
        self.trainer = BERTTrainer(
            model_name="bert-base-uncased",
            output_dir=str(self.model_output_dir),
            kaggle_datasets=self.kaggle_datasets
        )
        
        self.training_history = []
    
    def get_current_model_metrics(self) -> Optional[Dict[str, Any]]:
        """Get metrics of currently deployed model."""
        metrics_file = self.checkpoint_dir / "current_model_metrics.json"
        
        if metrics_file.exists():
            with open(metrics_file, 'r') as f:
                return json.load(f)
        
        return None
    
    def save_model_metrics(self, metrics: Dict[str, Any]):
        """Save model metrics to checkpoint."""
        metrics_file = self.checkpoint_dir / "current_model_metrics.json"
        
        with open(metrics_file, 'w') as f:
            json.dump(metrics, f, indent=2)
    
    def save_training_history(self, history: Dict[str, Any]):
        """Save training history."""
        history_entry = {
            'timestamp': datetime.now().isoformat(),
            **history
        }
        
        self.training_history.append(history_entry)
        
        history_file = self.checkpoint_dir / "training_history.json"
        with open(history_file, 'w') as f:
            json.dump(self.training_history, f, indent=2)
    
    def should_update_model(self, new_metrics: Dict[str, Any]) -> bool:
        """Check if new model is better than current."""
        current_metrics = self.get_current_model_metrics()
        
        if current_metrics is None:
            return True  # No existing model
        
        current_f1 = current_metrics.get('eval_metrics', {}).get('eval_f1', 0)
        new_f1 = new_metrics.get('eval_metrics', {}).get('eval_f1', 0)
        
        improvement = new_f1 - current_f1
        
        logger.info(f"F1 improvement: {improvement:.4f} (threshold: {self.min_improvement_threshold})")
        
        return improvement >= self.min_improvement_threshold
    
    def train_new_model(
        self,
        epochs: int = 3,
        force_update: bool = False
    ) -> Dict[str, Any]:
        """
        Train a new model from Kaggle datasets.
        
        Args:
            epochs: Number of training epochs
            force_update: Force update even if no improvement
            
        Returns:
            Training results
        """
        logger.info("Starting automatic model training...")
        
        try:
            # Train model from Kaggle
            history = self.trainer.auto_train_from_kaggle(epochs=epochs)
            
            # Check if model should be updated
            if force_update or self.should_update_model(history):
                # Save metrics
                self.save_model_metrics(history)
                self.save_training_history(history)
                
                logger.info("Model updated successfully!")
                
                # Signal for model reload (could trigger webhook or notification)
                self._notify_model_update(history)
                
                return {
                    'success': True,
                    'updated': True,
                    'history': history
                }
            else:
                logger.info("New model not better. Keeping current model.")
                
                return {
                    'success': True,
                    'updated': False,
                    'reason': 'No improvement',
                    'history': history
                }
                
        except Exception as e:
            logger.error(f"Error during training: {e}", exc_info=True)
            return {
                'success': False,
                'error': str(e)
            }
    
    def _notify_model_update(self, history: Dict[str, Any]):
        """Notify that model has been updated (can be extended for webhooks, etc.)."""
        logger.info(f"Model updated! New metrics: {history.get('eval_metrics', {})}")
        
        # Could add:
        # - Webhook notification
        # - Email notification
        # - Model versioning update in database
    
    def schedule_auto_training(self):
        """Schedule automatic retraining."""
        logger.info(f"Scheduling automatic retraining every {self.retrain_interval_hours} hours...")
        
        schedule.every(self.retrain_interval_hours).hours.do(self.train_new_model)
    
    def run_scheduler(self, blocking: bool = True):
        """Run the training scheduler."""
        self.schedule_auto_training()
        
        if blocking:
            logger.info("Training scheduler running. Press Ctrl+C to stop.")
            try:
                while True:
                    schedule.run_pending()
                    time.sleep(60)  # Check every minute
            except KeyboardInterrupt:
                logger.info("Scheduler stopped.")
        else:
            # Non-blocking mode - just run pending tasks
            schedule.run_pending()
    
    def start_continuous_training(self):
        """Start continuous training in background (non-blocking)."""
        import threading
        
        def run_scheduler():
            self.run_scheduler(blocking=True)
        
        scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
        scheduler_thread.start()
        
        logger.info("Continuous training scheduler started in background.")
        return scheduler_thread


def create_training_config(
    kaggle_datasets: List[str],
    output_dir: str = "models/bert",
    epochs: int = 3,
    retrain_hours: int = 24
) -> Dict[str, Any]:
    """Create training configuration."""
    return {
        'kaggle_datasets': kaggle_datasets,
        'output_dir': output_dir,
        'training': {
            'epochs': epochs,
            'batch_size': 16,
            'learning_rate': 2e-5
        },
        'auto_retrain': {
            'enabled': True,
            'interval_hours': retrain_hours,
            'min_improvement': 0.01
        },
        'created_at': datetime.now().isoformat()
    }


if __name__ == "__main__":
    # Example usage
    pipeline = AutoTrainingPipeline(
        kaggle_datasets=[
            'abhijitbiswas01/phishing-url-dataset',
            'daspartho/phishing-url-detection-dataset',
        ],
        retrain_interval_hours=24
    )
    
    # Train once
    result = pipeline.train_new_model(epochs=3)
    print(f"Training result: {result}")
    
    # Or start continuous training
    # pipeline.start_continuous_training()

