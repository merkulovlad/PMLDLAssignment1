# Preprocessing for inference
def preprocessing_infer(df, params):
    df = df.copy()
    df = df.drop(columns=params["columns_to_drop"], errors="ignore")

    df[["Fence", "FireplaceQu"]] = df[["Fence", "FireplaceQu"]].fillna("None")

    df["LotFrontage"] = df["Neighborhood"].map(params["lotfront_by_nb"])
    df["LotFrontage"] = df["LotFrontage"].fillna(params["lotfront_global"])

    df[params["bsmt_cat"]] = df[params["bsmt_cat"]].fillna("None")

    df[["GarageType", "GarageFinish", "GarageQual", "GarageCond"]] = df[
        ["GarageType", "GarageFinish", "GarageQual", "GarageCond"]
    ].fillna("None")
    df["GarageYrBlt"] = df["GarageYrBlt"].fillna(0)

    df["MasVnrType"] = df["MasVnrType"].fillna("None")
    df["MasVnrArea"] = df["MasVnrArea"].fillna(0.0)
    df["FireplaceQu"] = df["FireplaceQu"].fillna("None")

    if params["electrical_mode"] is not None:
        df["Electrical"] = df["Electrical"].fillna(params["electrical_mode"])

    df["TotalSF"] = df["TotalBsmtSF"] + df["1stFlrSF"] + df["2ndFlrSF"]
    df["TotalBath"] = (
        df["FullBath"]
        + 0.5 * df["HalfBath"]
        + df["BsmtFullBath"]
        + 0.5 * df["BsmtHalfBath"]
    )
    df["HouseAge"] = df["YrSold"] - df["YearBuilt"]
    df["RemodAge"] = df["YrSold"] - df["YearRemodAdd"]

    df["MSSubClass"] = df["MSSubClass"].astype(str)
    df["MoSold"] = df["MoSold"].astype(str)

    X = df[params["feature_columns"]]
    for c in params["cat_cols"]:
        X[c] = X[c].astype("object")
    return X
