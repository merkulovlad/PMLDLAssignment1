import json
import os

import pandas as pd
import requests
import streamlit as st
from pandas.api.types import is_numeric_dtype

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8080").rstrip("/")
API_URL = f"{BACKEND_URL}/predict"

# load dataset
df = pd.read_csv("data/test.csv").drop(columns=["Id"])

# load cat_cols from artifacts
with open("models/artifacts/preprocess_params.json") as f:
    params = json.load(f)
cat_cols = set(params.get("cat_cols", []))

feature_columns = df.columns.tolist()

st.title("🏡 House Price Predictor")

# sidebar: pick a row
row_idx = st.sidebar.number_input("Pick sample row", 0, len(df) - 1, 0)
row = df.iloc[row_idx]

features = {}
for col in feature_columns:
    series = df[col]
    is_cat = col in cat_cols or not is_numeric_dtype(series)
    if is_cat:
        # categorical → treat as string
        val = str(row[col]) if pd.notna(row[col]) else "None"
        features[col] = st.text_input(col, val)
    else:
        # numeric → safe float
        val = float(row[col]) if pd.notna(row[col]) else 0.0
        features[col] = st.number_input(col, value=val)

if st.button("Predict"):
    resp = requests.post(API_URL, json={"features": features})
    if resp.ok:
        price = resp.json().get("price")
        if price is None:
            st.warning("Prediction succeeded but response has no price field")
        else:
            st.success(f"Predicted price: ${price / 1000:.2f}K")
    else:
        st.error(resp.text)
