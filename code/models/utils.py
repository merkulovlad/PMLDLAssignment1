import json
import os
import logging
from typing import Dict, List, Tuple, Any, Optional
import pandas as pd
import numpy as np
from catboost import CatBoostRegressor

# Configure logging
def setup_logging(log_level: str = "INFO", log_file: Optional[str] = None) -> logging.Logger:
    """
    Setup logging configuration for the model utilities.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Optional log file path
    
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger("house_price_model")
    logger.setLevel(getattr(logging, log_level.upper()))
    
    # Clear existing handlers
    logger.handlers.clear()
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler (if specified)
    if log_file:
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger

# Data loading and validation utilities
def load_data(file_path: str, logger: Optional[logging.Logger] = None) -> pd.DataFrame:
    """
    Load data from CSV file with validation.
    
    Args:
        file_path: Path to the CSV file
        logger: Optional logger instance
    
    Returns:
        Loaded DataFrame
    
    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If file is empty or invalid
    """
    if logger is None:
        logger = logging.getLogger("house_price_model")
    
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Data file not found: {file_path}")
    
    try:
        df = pd.read_csv(file_path)
        logger.info(f"Successfully loaded data from {file_path}")
        logger.info(f"Data shape: {df.shape}")
        logger.info(f"Columns: {list(df.columns)}")
        return df
    except Exception as e:
        logger.error(f"Error loading data from {file_path}: {str(e)}")
        raise

# Model utilities
def save_model(model: CatBoostRegressor, model_path: str, logger: Optional[logging.Logger] = None) -> None:
    """
    Save CatBoost model to file.
    
    Args:
        model: Trained CatBoost model
        model_path: Path to save the model
        logger: Optional logger instance
    """
    if logger is None:
        logger = logging.getLogger("house_price_model")
    
    try:
        # Ensure directory exists
        os.makedirs(os.path.dirname(model_path), exist_ok=True)
        
        # Save model
        model.save_model(model_path)
        logger.info(f"Model saved to {model_path}")
    except Exception as e:
        logger.error(f"Error saving model to {model_path}: {str(e)}")
        raise

def load_model(model_path: str, logger: Optional[logging.Logger] = None) -> CatBoostRegressor:
    """
    Load CatBoost model from file.
    
    Args:
        model_path: Path to the saved model
        logger: Optional logger instance
    
    Returns:
        Loaded CatBoost model
    
    Raises:
        FileNotFoundError: If model file doesn't exist
    """
    if logger is None:
        logger = logging.getLogger("house_price_model")
    
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model file not found: {model_path}")
    
    try:
        model = CatBoostRegressor()
        model.load_model(model_path)
        logger.info(f"Model loaded from {model_path}")
        return model
    except Exception as e:
        logger.error(f"Error loading model from {model_path}: {str(e)}")
        raise

def save_artifacts(model: CatBoostRegressor, params: Dict[str, Any], feature_columns: List[str], 
                  artifacts_dir: str = "artifacts", logger: Optional[logging.Logger] = None) -> None:
    """
    Save all model artifacts (model, parameters, feature columns).
    
    Args:
        model: Trained CatBoost model
        params: Preprocessing parameters
        feature_columns: List of feature column names
        artifacts_dir: Directory to save artifacts
        logger: Optional logger instance
    """
    if logger is None:
        logger = logging.getLogger("house_price_model")
    
    try:
        # Ensure directory exists
        os.makedirs(artifacts_dir, exist_ok=True)
        
        # Save model
        model_path = os.path.join(artifacts_dir, "catboost_house_prices.cbm")
        save_model(model, model_path, logger)
        
        # Save preprocessing parameters
        params_path = os.path.join(artifacts_dir, "preprocess_params.json")
        with open(params_path, 'w') as f:
            json.dump(params, f, indent=2)
        logger.info(f"Preprocessing parameters saved to {params_path}")
        
        # Save feature columns
        features_path = os.path.join(artifacts_dir, "feature_columns.json")
        with open(features_path, 'w') as f:
            json.dump(feature_columns, f, indent=2)
        logger.info(f"Feature columns saved to {features_path}")
        
        logger.info(f"All artifacts saved to {artifacts_dir}")
    except Exception as e:
        logger.error(f"Error saving artifacts: {str(e)}")
        raise

def load_artifacts(artifacts_dir: str = "artifacts", logger: Optional[logging.Logger] = None) -> Tuple[CatBoostRegressor, Dict[str, Any], List[str]]:
    """
    Load all model artifacts.
    
    Args:
        artifacts_dir: Directory containing artifacts
        logger: Optional logger instance
    
    Returns:
        Tuple of (model, params, feature_columns)
    """
    if logger is None:
        logger = logging.getLogger("house_price_model")
    
    try:
        # Load model
        model_path = os.path.join(artifacts_dir, "catboost_house_prices.cbm")
        model = load_model(model_path, logger)
        
        # Load preprocessing parameters
        params_path = os.path.join(artifacts_dir, "preprocess_params.json")
        with open(params_path, 'r') as f:
            params = json.load(f)
        logger.info(f"Preprocessing parameters loaded from {params_path}")
        
        # Load feature columns
        features_path = os.path.join(artifacts_dir, "feature_columns.json")
        with open(features_path, 'r') as f:
            feature_columns = json.load(f)
        logger.info(f"Feature columns loaded from {features_path}")
        
        return model, params, feature_columns
    except Exception as e:
        logger.error(f"Error loading artifacts: {str(e)}")
        raise

def load_cat_idx(artifacts_dir: str = "models", logger: Optional[logging.Logger] = None) -> List[int]:
    """
    Load categorical feature indices from artifacts.
    
    Args:
        artifacts_dir: Directory containing artifacts
        logger: Optional logger instance
    
    Returns:
        List of categorical feature indices
    """
    if logger is None:
        logger = logging.getLogger("house_price_model")
    
    try:
        cat_idx_path = os.path.join(artifacts_dir, "cat_idx.json")
        with open(cat_idx_path, 'r') as f:
            cat_idx = json.load(f)
        logger.info(f"Categorical indices loaded from {cat_idx_path}")
        return cat_idx
    except Exception as e:
        logger.error(f"Error loading categorical indices: {str(e)}")
        raise

def save_categorical_indices(
    cat_idx: Dict[str, Any],
    logger: logging.Logger,
    artifacts_dir: str = "models/artifacts"
) -> None:
    """
    Save categorical feature indices into code/models/artifacts/cat_idx.json.

    Args:
        cat_idx: Dictionary of categorical indices
        logger: Logger instance for logging messages
    """

    path = os.path.join(artifacts_dir, "cat_idx.json")
    with open(path, "w") as f:
        json.dump(cat_idx, f)

    logger.info("Categorical indices saved to %s", path)
