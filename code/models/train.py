from code.datasets.preprocess import preprocessing_train
from code.models.utils import (
    load_data,
    save_artifacts,
    save_categorical_indices,
    setup_logging,
)

import numpy as np
from catboost import CatBoostRegressor, Pool
from sklearn.metrics import mean_squared_error
from sklearn.model_selection import train_test_split

# Setup logging
logger = setup_logging(log_level="INFO", log_file="models/training.log")

# Load data
logger.info("Loading training data...")
df = load_data("data/train.csv", logger)

# Preprocess data
logger.info("Preprocessing data...")
X, y, params = preprocessing_train(df, logger)

# Split data
logger.info("Splitting data into train/validation sets...")
X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.10, random_state=42)

# Get categorical indices from preprocessing parameters
cat_idx = params["cat_idx"]

# Create data pools
logger.info("Creating CatBoost data pools...")
train_pool = Pool(X_train, y_train, cat_features=cat_idx)
val_pool = Pool(X_val, y_val, cat_features=cat_idx)

# Train model
logger.info("Training CatBoost model...")
model = CatBoostRegressor(
    depth=8,
    learning_rate=0.05,
    loss_function="RMSE",
    eval_metric="RMSE",
    iterations=5000,
    od_type="Iter",
    od_wait=100,
    random_seed=42,
    verbose=200,
)

model.fit(train_pool, eval_set=val_pool, use_best_model=True)
logger.info("Model training completed")

# Evaluate model
logger.info("Evaluating model...")
pred_val_log = model.predict(val_pool)
rmse_log = mean_squared_error(y_val, pred_val_log) ** 0.5
pred_val = np.expm1(pred_val_log)
rmse = mean_squared_error(np.expm1(y_val), pred_val) ** 0.5

logger.info(f"RMSE(log1p): {rmse_log:.5f}")
logger.info(f"RMSE: {rmse:.2f}")

# Save artifacts using utility function
logger.info("Saving model artifacts...")
save_artifacts(
    model=model,
    params=params,
    feature_columns=list(X.columns),
    artifacts_dir="models/artifacts",
    logger=logger,
)

# Also save categorical indices separately for compatibility
save_categorical_indices(cat_idx, logger=logger)
logger.info("Training pipeline completed successfully!")
