# PMLDLAssignment1

End-to-end house price prediction pipeline built for the Kaggle "House Prices" dataset.  
The project covers data preprocessing, model training with CatBoost, a gRPC model-serving layer (`models_service` in Python),  
a Go HTTP gateway that connects to it via gRPC, and a Streamlit frontend. Everything is wired together with Docker Compose  
so you can train locally and deploy the stack with minimal setup.  

This is a project for educational purposes, and of course there is no need for a microservice architecture  
for such a small dataset — it is mainly to demonstrate end-to-end MLOps concepts and practice this architecture.

## Repository layout

- `code/datasets/` – data preprocessing logic shared by training and inference
- `code/models/` – training script and utility helpers for saving/loading artifacts
- `code/deployment/api/` – production serving stack (Python gRPC model service + Go gateway)
- `code/deployment/frontend/` – Streamlit UI for interactive predictions
- `data/` – training and test CSVs (not committed; expected to match Kaggle files)
- `models/artifacts/` – saved CatBoost model, preprocessing parameters, and feature list
- `docker-compose.yml` – orchestration for the Python model service, Go gateway, and frontend

## Prerequisites

- Python 3.12 for training and the Python model service
- Go 1.21 for the gateway (only needed outside of Docker)
- Docker and Docker Compose (v2) for containerised deployment

Optional: create a virtual environment with `python -m venv .venv` and activate it while running training scripts locally.

## Environment variables

The API stack reads configuration from `code/deployment/api/.env`. A template is provided and should be copied before running anything:

```bash
cp code/deployment/api/.env.example code/deployment/api/.env
```

You can adjust the files paths or ports inside the copied file if needed.

## Data setup

1. Download the Kaggle "House Prices: Advanced Regression Techniques" dataset.
2. Place `train.csv` and `test.csv` under `data/` (keep the original headers).

The Streamlit app assumes `data/test.csv` is present to pre-populate the UI.

## Train the model locally

1. Install Python dependencies (also used by the model service):
   ```bash
   pip install -r code/deployment/api/models_service/requirements.txt
   ```
2. Run the training pipeline:
   ```bash
   python -m code.models.train
   ```

Artifacts end up in `models/artifacts/`:
- `catboost_house_prices.cbm` – trained CatBoost model
- `preprocess_params.json` – preprocessing configuration (categorical columns, medians, etc.)
- `feature_columns.json` – feature ordering used during training

Training logs go to `models/training.log`.

## Run the serving stack with Docker Compose

1. Ensure `models/artifacts/` contains the trained model files (copy them in if you trained elsewhere).
2. Build and start the services:
   ```bash
   docker compose up --build
   ```
3. Available endpoints:
   - Gateway REST API: `http://localhost:8080`
     - `GET /healthz` – health check
     - `POST /predict` – JSON payload with `{"features": {...}}`
   - Streamlit frontend: `http://localhost:8501`

Stop the stack with `Ctrl+C` or `docker compose down`.






Set `BACKEND_URL` for the frontend if the gateway is not on the default `http://localhost:8080`.

## REST API example

```bash
curl -X POST http://localhost:8080/predict \
  -H 'Content-Type: application/json' \
  -d '{
    "features": {
      "OverallQual": 7,
      "GrLivArea": 1710,
      "Neighborhood": "CollgCr",
      "TotalSF": 2000
    }
  }'
```

Successful responses return:

```json
{"price": 208123.4375}
```

Missing features are automatically filled with defaults derived from training.



