import logging
from typing import Optional

import numpy as np
import pandas as pd


# Preprocessing for training and inference
def preprocessing_train(
    df: pd.DataFrame, logger: Optional[logging.Logger] = None
) -> tuple[pd.DataFrame, pd.Series, dict]:
    if logger is None:
        logger = logging.getLogger("preprocessing")

    logger.info("Starting data preprocessing...")
    logger.info(f"Input data shape: {df.shape}")

    # Drop columns with too many missing values
    df = df.copy()
    columns_to_drop = ["Id", "PoolQC", "MiscFeature", "Alley"]
    df = df.drop(columns=columns_to_drop, errors="ignore")
    logger.info(f"Dropped columns: {columns_to_drop}")
    logger.info(f"Data shape after dropping columns: {df.shape}")
    # Fill NaN values for categorical features where NaN means absence of feature
    logger.info("Filling NaN values for categorical features...")
    columns_to_fillNan = ["Fence", "FireplaceQu"]
    df[columns_to_fillNan] = df[columns_to_fillNan].fillna("None")
    logger.info(f"Filled NaN with 'None' for: {columns_to_fillNan}")

    # Fill NaN values for numerical features, using median by neighborhood or global median if no data in neighborhood
    logger.info("Filling NaN values for LotFrontage using neighborhood medians...")
    lotfront_by_nb = df.groupby("Neighborhood")["LotFrontage"].median().to_dict()
    lotfront_global = float(df["LotFrontage"].median())
    df["LotFrontage"] = df["Neighborhood"].map(lotfront_by_nb)
    df["LotFrontage"] = df["LotFrontage"].fillna(lotfront_global)
    logger.info(f"LotFrontage global median: {lotfront_global}")
    # Fill NaN values for basement and garage features where NaN means absence of feature
    logger.info("Filling NaN values for basement and garage features...")
    bsmt_cat = ["BsmtQual", "BsmtCond", "BsmtExposure", "BsmtFinType1", "BsmtFinType2"]
    df[bsmt_cat] = df[bsmt_cat].fillna("None")
    logger.info(f"Filled basement categorical features with 'None': {bsmt_cat}")

    garage_cat = ["GarageType", "GarageFinish", "GarageQual", "GarageCond"]
    df[garage_cat] = df[garage_cat].fillna("None")
    df["GarageYrBlt"] = df["GarageYrBlt"].fillna(0)
    logger.info(f"Filled garage categorical features with 'None': {garage_cat}")
    logger.info("Filled GarageYrBlt with 0")

    # Fill NaN values for Masonry veneer type and area
    logger.info("Filling NaN values for masonry veneer features...")
    df["MasVnrType"] = df["MasVnrType"].fillna("None")
    df["MasVnrArea"] = df["MasVnrArea"].fillna(0.0)
    df["FireplaceQu"] = df["FireplaceQu"].fillna("None")
    logger.info(
        "Filled MasVnrType with 'None', MasVnrArea with 0.0, FireplaceQu with 'None'"
    )

    # Fill NaN values for Electrical with the most frequent value
    logger.info("Filling NaN values for Electrical with most frequent value...")
    electrical_mode = df["Electrical"].mode(dropna=True)
    electrical_mode = electrical_mode.iloc[0] if not electrical_mode.empty else None
    if electrical_mode is not None:
        df["Electrical"] = df["Electrical"].fillna(electrical_mode)
        logger.info(f"Filled Electrical with mode: {electrical_mode}")
    else:
        logger.warning("No mode found for Electrical column")
    # Feature engineering
    logger.info("Performing feature engineering...")
    # Total square footage, total bathrooms, house age, remodel age
    df["TotalSF"] = df["TotalBsmtSF"] + df["1stFlrSF"] + df["2ndFlrSF"]
    df["TotalBath"] = (
        df["FullBath"]
        + 0.5 * df["HalfBath"]
        + df["BsmtFullBath"]
        + 0.5 * df["BsmtHalfBath"]
    )
    df["HouseAge"] = df["YrSold"] - df["YearBuilt"]
    df["RemodAge"] = df["YrSold"] - df["YearRemodAdd"]
    logger.info("Created engineered features: TotalSF, TotalBath, HouseAge, RemodAge")

    # Convert some numerical features to categorical
    logger.info("Converting numerical features to categorical...")
    df["MSSubClass"] = df["MSSubClass"].astype(str)
    df["MoSold"] = df["MoSold"].astype(str)
    logger.info("Converted MSSubClass and MoSold to categorical")

    # Separate target and features
    logger.info("Separating target and features...")
    y = np.log1p(df["SalePrice"])
    X = df.drop(columns=["SalePrice"])
    logger.info(f"Target shape: {y.shape}, Features shape: {X.shape}")
    # Identify categorical features and their indices
    logger.info("Identifying categorical features...")
    cat_cols = [
        "MSSubClass",
        "MSZoning",
        "Street",
        "LotShape",
        "LandContour",
        "Utilities",
        "LotConfig",
        "LandSlope",
        "Neighborhood",
        "Condition1",
        "Condition2",
        "BldgType",
        "HouseStyle",
        "RoofStyle",
        "RoofMatl",
        "Exterior1st",
        "Exterior2nd",
        "MasVnrType",
        "ExterQual",
        "ExterCond",
        "Foundation",
        "BsmtQual",
        "BsmtCond",
        "BsmtExposure",
        "BsmtFinType1",
        "BsmtFinType2",
        "Heating",
        "HeatingQC",
        "CentralAir",
        "Electrical",
        "KitchenQual",
        "Functional",
        "FireplaceQu",
        "GarageType",
        "GarageFinish",
        "GarageQual",
        "GarageCond",
        "PavedDrive",
        "Fence",
        "SaleType",
        "SaleCondition",
        "MoSold",
    ]

    cat_cols = [c for c in cat_cols if c in X.columns]
    for c in cat_cols:
        X[c] = X[c].astype("object")
    cat_idx = [X.columns.get_loc(c) for c in cat_cols]
    logger.info(f"Found {len(cat_cols)} categorical features")
    logger.info(f"Categorical features: {cat_cols}")
    logger.info(f"Categorical indices: {cat_idx}")

    # Create parameters dictionary
    logger.info("Creating preprocessing parameters...")
    params = {
        "lotfront_by_nb": lotfront_by_nb,
        "lotfront_global": lotfront_global,
        "electrical_mode": electrical_mode,
        "columns_to_drop": columns_to_drop,
        "bsmt_cat": bsmt_cat,
        "garage_cat": garage_cat,
        "cat_cols": cat_cols,
        "cat_idx": cat_idx,
        "feature_columns": list(X.columns),
    }

    logger.info("Preprocessing completed successfully!")
    logger.info(f"Final data shape - Features: {X.shape}, Target: {y.shape}")
    return X, y, params
