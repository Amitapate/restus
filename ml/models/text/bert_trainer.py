"""BERT model trainer with automatic training pipeline from Kaggle datasets."""
import os
import json
from typing import Dict, Any, Optional, List, Tuple
from pathlib import Path
from decimal import Decimal
import logging

try:
    import torch
    import torch.nn as nn
    from torch.utils.data import Dataset, DataLoader
    from transformers import (
        BertTokenizer,
        BertForSequenceClassification,
        BertConfig,
        Trainer,
        TrainingArguments,
        EarlyStoppingCallback
    )
    from transformers import AutoTokenizer, AutoModelForSequenceClassification
    from datasets import Dataset as HFDataset
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
    import pandas as pd
    import numpy as np
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    torch = None

from ml.models.text.bert import BERTTextModel

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PhishingDataset(Dataset):
    """PyTorch dataset for phishing URL/text classification."""
    
    def __init__(self, texts: List[str], labels: List[int], tokenizer, max_length: int = 512):
        self.texts = texts
        self.labels = labels
        self.tokenizer = tokenizer
        self.max_length = max_length
    
    def __len__(self):
        return len(self.texts)
    
    def __getitem__(self, idx):
        text = str(self.texts[idx])
        label = self.labels[idx]
        
        encoding = self.tokenizer(
            text,
            truncation=True,
            padding='max_length',
            max_length=self.max_length,
            return_tensors='pt'
        )
        
        return {
            'input_ids': encoding['input_ids'].flatten(),
            'attention_mask': encoding['attention_mask'].flatten(),
            'labels': torch.tensor(label, dtype=torch.long)
        }


class BERTTrainer:
    """BERT model trainer with automatic training from Kaggle datasets."""
    
    def __init__(
        self,
        model_name: str = "bert-base-uncased",
        output_dir: str = "models/bert",
        kaggle_datasets: Optional[List[str]] = None
    ):
        """
        Initialize BERT trainer.
        
        Args:
            model_name: Base BERT model name (can be from HuggingFace or Kaggle)
            output_dir: Directory to save trained models
            kaggle_datasets: List of Kaggle dataset URLs or dataset names
        """
        self.model_name = model_name
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.kaggle_datasets = kaggle_datasets or []
        self.device = torch.device("cuda" if torch and torch.cuda.is_available() else "cpu") if torch else None
        self.tokenizer = None
        self.model = None
        
    def download_from_kaggle(self, dataset: str, save_path: str) -> Optional[str]:
        """
        Download dataset from Kaggle.
        
        Args:
            dataset: Kaggle dataset identifier (e.g., 'username/dataset-name')
            save_path: Path to save the downloaded dataset
            
        Returns:
            Path to downloaded dataset or None if failed
        """
        if not TRANSFORMERS_AVAILABLE:
            logger.warning("Transformers not available. Cannot download from Kaggle.")
            return None
        
        try:
            import kaggle
            from kaggle.api.kaggle_api_extended import KaggleApi
            
            api = KaggleApi()
            api.authenticate()
            
            # Download dataset
            logger.info(f"Downloading dataset {dataset} from Kaggle...")
            logger.info(f"Dataset URL: https://www.kaggle.com/datasets/{dataset}")
            
            try:
                api.dataset_download_files(dataset, path=save_path, unzip=True)
                logger.info(f"Dataset downloaded to {save_path}")
                return save_path
            except Exception as download_error:
                error_str = str(download_error)
                if "403" in error_str or "Forbidden" in error_str:
                    logger.warning(
                        f"403 Forbidden for dataset {dataset}. "
                        "This usually means you need to accept the dataset's terms on Kaggle first. "
                        f"Visit: https://www.kaggle.com/datasets/{dataset} and click 'New Notebook' or 'Download' to accept terms."
                    )
                elif "404" in error_str or "Not Found" in error_str:
                    logger.warning(f"Dataset {dataset} not found. It may be private or deleted.")
                else:
                    logger.error(f"Error downloading dataset: {download_error}")
                return None
            
        except ImportError:
            logger.warning("Kaggle API not installed. Install with: pip install kaggle")
            return None
        except Exception as e:
            logger.error(f"Error downloading from Kaggle: {e}")
            return None
    
    def load_kaggle_phishing_datasets(self) -> Optional[pd.DataFrame]:
        """
        Load and combine popular phishing datasets from Kaggle.
        
        Alternative datasets to try:
        - siddharthkaranjkar/phishing-url-detection
        - pawanrao/email-classification-dataset
        - or use custom data by placing CSV files in data/kaggle/
        """
        all_data = []
        
        # FIRST: Check for manually downloaded/created datasets in data/kaggle/ (priority)
        manual_data_dir = Path("data/kaggle")
        if manual_data_dir.exists():
            for csv_file in manual_data_dir.rglob("*.csv"):
                try:
                    df = pd.read_csv(csv_file)
                    logger.info(f"Loaded manual dataset: {csv_file.name} ({len(df)} rows)")
                    df = self._standardize_dataset(df)
                    if df is not None and len(df) > 0:
                        all_data.append(df)
                        logger.info(f"Successfully standardized dataset: {csv_file.name}")
                except Exception as e:
                    logger.warning(f"Error loading {csv_file}: {e}")
        
        # If we found manual datasets, use those (don't try Kaggle API)
        if all_data:
            combined_df = pd.concat(all_data, ignore_index=True)
            logger.info(f"Using manual datasets: {len(combined_df)} total rows")
            return combined_df
        
        # SECOND: Try downloading from Kaggle (only if no manual data)
        kaggle_datasets = self.kaggle_datasets or [
            'siddharthkaranjkar/phishing-url-detection',  # Alternative dataset
        ]
        
        kaggle_dir = Path("data/kaggle")
        kaggle_dir.mkdir(parents=True, exist_ok=True)
        
        for dataset_name in kaggle_datasets:
            dataset_path = kaggle_dir / dataset_name.replace('/', '_')
            
            # Download if not exists
            if not dataset_path.exists():
                self.download_from_kaggle(dataset_name, str(dataset_path))
            
            # Load CSV files
            for csv_file in dataset_path.rglob("*.csv"):
                try:
                    df = pd.read_csv(csv_file)
                    logger.info(f"Loaded {len(df)} rows from {csv_file.name}")
                    
                    # Standardize column names
                    df = self._standardize_dataset(df)
                    if df is not None:
                        all_data.append(df)
                        
                except Exception as e:
                    logger.warning(f"Error loading {csv_file}: {e}")
        
        if all_data:
            combined_df = pd.concat(all_data, ignore_index=True)
            logger.info(f"Combined dataset: {len(combined_df)} rows")
            return combined_df
        
        return None
    
    def _standardize_dataset(self, df: pd.DataFrame) -> Optional[pd.DataFrame]:
        """Standardize different dataset formats to common format."""
        # Common column name mappings (include 'text' which is our standard)
        url_columns = ['text', 'url', 'URL', 'link', 'Link', 'website', 'Website', 'domain', 'Domain']
        label_columns = ['label', 'Label', 'phishing', 'Phishing', 'is_phishing', 'type', 'Type', 'result', 'Result']
        
        # Find URL column
        url_col = None
        for col in url_columns:
            if col in df.columns:
                url_col = col
                break
        
        if url_col is None:
            logger.warning(f"No URL column found in dataset. Columns: {df.columns.tolist()}")
            return None
        
        # Find label column
        label_col = None
        for col in label_columns:
            if col in df.columns:
                label_col = col
                break
        
        if label_col is None:
            logger.warning(f"No label column found in dataset. Columns: {df.columns.tolist()}")
            return None
        
        # Create standardized dataframe
        standardized = pd.DataFrame({
            'text': df[url_col].astype(str),
            'label': df[label_col]
        })
        
        # Convert labels to binary (0 = legitimate, 1 = phishing)
        standardized['label'] = standardized['label'].apply(self._normalize_label)
        
        # Remove invalid rows
        standardized = standardized[
            (standardized['text'].notna()) & 
            (standardized['text'] != '') & 
            (standardized['label'].isin([0, 1]))
        ]
        
        return standardized
    
    def _normalize_label(self, label) -> int:
        """Normalize label to 0 (legitimate) or 1 (phishing)."""
        if pd.isna(label):
            return 0
        
        label_str = str(label).lower()
        
        # Phishing indicators
        if label_str in ['1', 'phishing', 'bad', 'malicious', 'yes', 'true']:
            return 1
        
        # Legitimate indicators
        if label_str in ['0', 'legitimate', 'good', 'benign', 'no', 'false', 'safe']:
            return 0
        
        # Try to parse as number
        try:
            num = float(label)
            return 1 if num > 0.5 else 0
        except:
            return 0
    
    def prepare_data(
        self,
        texts: List[str],
        labels: List[int],
        test_size: float = 0.2,
        val_size: float = 0.1
    ) -> Tuple[DataLoader, DataLoader, DataLoader]:
        """Prepare data loaders for training."""
        if not TRANSFORMERS_AVAILABLE or not self.tokenizer:
            raise ValueError("Tokenizer not initialized. Call initialize_model() first.")
        
        # Split data
        X_temp, X_test, y_temp, y_test = train_test_split(
            texts, labels, test_size=test_size, random_state=42, stratify=labels
        )
        
        X_train, X_val, y_train, y_val = train_test_split(
            X_temp, y_temp, test_size=val_size / (1 - test_size), random_state=42, stratify=y_temp
        )
        
        logger.info(f"Train: {len(X_train)}, Val: {len(X_val)}, Test: {len(X_test)}")
        
        # Create datasets
        train_dataset = PhishingDataset(X_train, y_train, self.tokenizer)
        val_dataset = PhishingDataset(X_val, y_val, self.tokenizer)
        test_dataset = PhishingDataset(X_test, y_test, self.tokenizer)
        
        # Create data loaders
        train_loader = DataLoader(train_dataset, batch_size=16, shuffle=True)
        val_loader = DataLoader(val_dataset, batch_size=16, shuffle=False)
        test_loader = DataLoader(test_dataset, batch_size=16, shuffle=False)
        
        return train_loader, val_loader, test_loader
    
    def initialize_model(self, num_labels: int = 2):
        """Initialize BERT model and tokenizer."""
        if not TRANSFORMERS_AVAILABLE:
            raise ValueError("Transformers library not available. Install with: pip install transformers")
        
        logger.info(f"Initializing model: {self.model_name}")
        
        # Try to load from local path first (if trained before)
        local_model_path = self.output_dir / "best_model"
        if local_model_path.exists():
            logger.info(f"Loading existing model from {local_model_path}")
            try:
                self.tokenizer = AutoTokenizer.from_pretrained(str(local_model_path))
                self.model = AutoModelForSequenceClassification.from_pretrained(
                    str(local_model_path)
                )
                logger.info("Loaded existing trained model")
                return
            except Exception as e:
                logger.warning(f"Could not load existing model: {e}. Using base model.")
        
        # Load base model with dropout for regularization
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        self.model = AutoModelForSequenceClassification.from_pretrained(
            self.model_name,
            num_labels=num_labels,
            hidden_dropout_prob=0.3,  # Add dropout to reduce overfitting
            attention_probs_dropout_prob=0.1  # Attention dropout
        )
        
        self.model.to(self.device)
        logger.info(f"Model initialized on device: {self.device}")
    
    def train(
        self,
        train_texts: List[str],
        train_labels: List[int],
        val_texts: Optional[List[str]] = None,
        val_labels: Optional[List[int]] = None,
        epochs: int = 3,
        batch_size: int = 16,
        learning_rate: float = 2e-5,
        use_kaggle_data: bool = True
    ) -> Dict[str, Any]:
        """
        Train BERT model on phishing detection data.
        
        Args:
            train_texts: Training text/URLs
            train_labels: Training labels (0=legitimate, 1=phishing)
            val_texts: Validation texts (optional)
            val_labels: Validation labels (optional)
            epochs: Number of training epochs
            batch_size: Batch size for training
            learning_rate: Learning rate
            use_kaggle_data: Whether to augment with Kaggle datasets
            
        Returns:
            Training metrics and history
        """
        if not TRANSFORMERS_AVAILABLE:
            raise ValueError("Transformers not available. Cannot train model.")
        
        logger.info("Starting BERT training pipeline...")
        
        # Initialize model
        if not self.model:
            self.initialize_model()
        
        # Augment with Kaggle data if requested
        if use_kaggle_data:
            logger.info("Augmenting training data with Kaggle datasets...")
            kaggle_df = self.load_kaggle_phishing_datasets()
            
            if kaggle_df is not None and len(kaggle_df) > 0:
                kaggle_texts = kaggle_df['text'].tolist()
                kaggle_labels = kaggle_df['label'].tolist()
                
                # Combine with provided data
                all_texts = train_texts + kaggle_texts
                all_labels = train_labels + kaggle_labels
                
                logger.info(f"Combined dataset: {len(all_texts)} samples")
                train_texts = all_texts
                train_labels = all_labels
        
        # Prepare validation data
        if val_texts is None:
            # Split training data for validation
            from sklearn.model_selection import train_test_split
            train_texts, val_texts, train_labels, val_labels = train_test_split(
                train_texts, train_labels, test_size=0.1, random_state=42, stratify=train_labels
            )
        
        # Create HuggingFace datasets
        train_data = {
            'text': train_texts,
            'label': train_labels
        }
        val_data = {
            'text': val_texts,
            'label': val_labels
        }
        
        train_dataset = HFDataset.from_dict(train_data)
        val_dataset = HFDataset.from_dict(val_data)
        
        def tokenize_function(examples):
            return self.tokenizer(
                examples['text'],
                truncation=True,
                padding='max_length',
                max_length=512
            )
        
        train_dataset = train_dataset.map(tokenize_function, batched=True)
        val_dataset = val_dataset.map(tokenize_function, batched=True)
        
        # Training arguments
        training_args = TrainingArguments(
            output_dir=str(self.output_dir),
            num_train_epochs=epochs,
            per_device_train_batch_size=batch_size,
            per_device_eval_batch_size=batch_size,
            learning_rate=learning_rate,
            weight_decay=0.05,  # Increased weight decay for regularization
            logging_dir=str(self.output_dir / "logs"),
            logging_steps=100,
            eval_strategy="epoch",  # Updated parameter name
            save_strategy="epoch",
            load_best_model_at_end=True,
            metric_for_best_model="eval_f1",  # Updated metric name
            greater_is_better=True,
            save_total_limit=1,  # Reduce to save disk space
            fp16=torch.cuda.is_available() if torch else False,
            save_steps=500,  # Save less frequently to reduce I/O
        )
        
        # Metrics computation
        def compute_metrics(eval_pred):
            predictions, labels = eval_pred
            predictions = np.argmax(predictions, axis=1)
            
            accuracy = accuracy_score(labels, predictions)
            precision = precision_score(labels, predictions, average='weighted')
            recall = recall_score(labels, predictions, average='weighted')
            f1 = f1_score(labels, predictions, average='weighted')
            
            return {
                'accuracy': accuracy,
                'precision': precision,
                'recall': recall,
                'f1': f1
            }
        
        # Create trainer
        trainer = Trainer(
            model=self.model,
            args=training_args,
            train_dataset=train_dataset,
            eval_dataset=val_dataset,
            compute_metrics=compute_metrics,
            callbacks=[EarlyStoppingCallback(early_stopping_patience=3)]
        )
        
        # Train
        logger.info("Training model...")
        train_result = trainer.train()
        
        # Save best model
        best_model_path = self.output_dir / "best_model"
        trainer.save_model(str(best_model_path))
        self.tokenizer.save_pretrained(str(best_model_path))
        
        logger.info(f"Model saved to {best_model_path}")
        
        # Evaluate
        logger.info("Evaluating model...")
        eval_results = trainer.evaluate()
        
        # Training history
        history = {
            'train_loss': train_result.training_loss,
            'eval_metrics': eval_results,
            'model_path': str(best_model_path)
        }
        
        logger.info(f"Training complete! Metrics: {eval_results}")
        
        return history
    
    def load_trained_model(self, model_path: Optional[str] = None) -> BERTTextModel:
        """
        Load trained model as BERTTextModel for inference.
        
        Args:
            model_path: Path to trained model (defaults to best_model in output_dir)
            
        Returns:
            BERTTextModel instance ready for prediction
        """
        if model_path is None:
            model_path = str(self.output_dir / "best_model")
        
        if not os.path.exists(model_path):
            raise ValueError(f"Model path does not exist: {model_path}")
        
        bert_model = BERTTextModel(model_name=model_path)
        bert_model.load(model_path=model_path)
        
        return bert_model
    
    def auto_train_from_kaggle(self, epochs: int = 3, use_sample_data: bool = True) -> Dict[str, Any]:
        """
        Automatically download datasets from Kaggle and train model.
        
        Args:
            epochs: Number of training epochs
            use_sample_data: Use sample data if Kaggle download fails
            
        Returns:
            Training history and metrics
        """
        logger.info("Starting automatic training from Kaggle datasets...")
        
        # Download and load Kaggle datasets
        kaggle_df = self.load_kaggle_phishing_datasets()
        
        # Fallback to sample data if Kaggle download fails
        if kaggle_df is None or len(kaggle_df) == 0:
            if use_sample_data:
                logger.warning("No Kaggle data loaded. Creating sample training data...")
                kaggle_df = self._create_sample_data()
                
                if kaggle_df is None or len(kaggle_df) == 0:
                    raise ValueError(
                        "No training data available. "
                        "Either:\n"
                        "1. Accept dataset terms on Kaggle (visit dataset pages and click 'New Notebook' or 'Download')\n"
                        "2. Provide your own training data\n"
                        "3. Use sample data: python scripts/create_sample_training_data.py"
                    )
            else:
                raise ValueError(
                    "No data loaded from Kaggle. Check dataset identifiers and ensure you've accepted dataset terms on Kaggle."
                )
        
        # Initialize model
        self.initialize_model()
        
        # Train
        texts = kaggle_df['text'].tolist()
        labels = kaggle_df['label'].tolist()
        
        history = self.train(
            train_texts=texts,
            train_labels=labels,
            epochs=epochs,
            use_kaggle_data=False  # Already using data
        )
        
        return history
    
    def _create_sample_data(self) -> Optional[pd.DataFrame]:
        """Create or load sample training data."""
        sample_data_path = Path("data/sample_phishing_data.csv")
        
        # Try to load existing sample data
        if sample_data_path.exists():
            try:
                df = pd.read_csv(sample_data_path)
                logger.info(f"Loaded sample data from {sample_data_path}: {len(df)} rows")
                return df
            except Exception as e:
                logger.warning(f"Could not load sample data: {e}")
        
        # Create sample data
        logger.info("Creating sample training data...")
        try:
            # Import and run the sample data creation
            import sys
            import subprocess
            sample_script = Path("scripts/create_sample_training_data.py")
            
            if sample_script.exists():
                # Run the script to create sample data
                result = subprocess.run(
                    [sys.executable, str(sample_script)],
                    capture_output=True,
                    text=True
                )
                
                if sample_data_path.exists():
                    df = pd.read_csv(sample_data_path)
                    logger.info(f"Created and loaded sample data: {len(df)} rows")
                    return df
            else:
                # Create basic sample data inline
                phishing_urls = [
                    "http://verify-paypal-security.com/login",
                    "https://secure-banking-verification.net/account",
                    "http://amazon-payment-update.info/confirm",
                ]
                legitimate_urls = [
                    "https://www.paypal.com",
                    "https://www.amazon.com",
                    "https://www.microsoft.com",
                ]
                
                data = {
                    'text': phishing_urls + legitimate_urls,
                    'label': [1] * len(phishing_urls) + [0] * len(legitimate_urls)
                }
                
                df = pd.DataFrame(data)
                df.to_csv(sample_data_path, index=False)
                logger.info(f"Created basic sample data: {len(df)} rows")
                return df
                
        except Exception as e:
            logger.error(f"Could not create sample data: {e}")
            return None

