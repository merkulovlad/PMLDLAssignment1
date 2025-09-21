import os
import threading
from code.deployment.api.models_service import predict_pb2, predict_pb2_grpc
from code.deployment.api.models_service.preprocess_infer import preprocessing_infer
from code.models.utils import load_artifacts, setup_logging
from concurrent import futures
from pathlib import Path
from typing import Any, Dict

import grpc
import numpy as np
import pandas as pd
from dotenv import load_dotenv
from google.protobuf.struct_pb2 import Struct
from google.protobuf.struct_pb2 import Value as PBValue

ENV_PATH = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(ENV_PATH)

_DEFAULT_ARTIFACTS_DIR = Path(__file__).resolve().parents[4] / "models" / "artifacts"
_raw_artifacts_dir = os.getenv("ARTIFACTS_DIR", str(_DEFAULT_ARTIFACTS_DIR))
_artifacts_path = Path(_raw_artifacts_dir).expanduser()
if not _artifacts_path.is_absolute():
    # Interpret relative paths alongside the .env file for consistency
    _artifacts_path = (ENV_PATH.parent / _artifacts_path).resolve()

_artifacts_path.mkdir(parents=True, exist_ok=True)
ARTIFACTS_DIR = str(_artifacts_path)

GRPC_PORT = os.getenv("GRPC_PORT", "50051")

logger = setup_logging(log_level="INFO")

# ---------- Lazy, thread-safe singleton for artifacts ----------
_ARTIFACTS_LOCK = threading.Lock()
_ARTIFACTS = {
    "loaded": False,
    "model": None,
    "params": None,
    "feature_columns": None,
    "cat_cols": set(),
}


def get_artifacts():
    if _ARTIFACTS["loaded"]:
        return (
            _ARTIFACTS["model"],
            _ARTIFACTS["params"],
            _ARTIFACTS["feature_columns"],
            _ARTIFACTS["cat_cols"],
        )
    with _ARTIFACTS_LOCK:
        if not _ARTIFACTS["loaded"]:
            model, params, feature_columns = load_artifacts(ARTIFACTS_DIR, logger)
            feature_columns = list(feature_columns)
            cat_cols = set(params.get("cat_cols", []))
            _ARTIFACTS.update(
                dict(
                    loaded=True,
                    model=model,
                    params=params,
                    feature_columns=feature_columns,
                    cat_cols=cat_cols,
                )
            )
            logger.info(
                "Artifacts loaded once: %s (features=%d)",
                ARTIFACTS_DIR,
                len(feature_columns),
            )
    return (
        _ARTIFACTS["model"],
        _ARTIFACTS["params"],
        _ARTIFACTS["feature_columns"],
        _ARTIFACTS["cat_cols"],
    )


def _pbvalue_to_py(v: PBValue) -> Any:
    kind = v.WhichOneof("kind")
    if kind == "number_value":
        return v.number_value
    if kind == "string_value":
        return v.string_value
    if kind == "bool_value":
        return bool(v.bool_value)
    # null_value / list_value / struct_value -> treat as None or flatten if needed
    return None


def struct_to_dict(s: Struct) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for k, v in s.fields.items():
        out[k] = _pbvalue_to_py(v)
    return out


class ModelService(predict_pb2_grpc.ModelServiceServicer):
    def Predict(self, request, context):
        model, params, feature_columns, cat_cols = get_artifacts()

        if not isinstance(request.features, Struct):
            context.set_code(grpc.StatusCode.INVALID_ARGUMENT)
            context.set_details("features must be google.protobuf.Struct")
            return predict_pb2.PredictResponse()

        features_dict = struct_to_dict(request.features)

        numeric_features: Dict[str, float] = {}
        categorical_features: Dict[str, str] = {}

        for k, v in features_dict.items():
            if k in cat_cols:
                categorical_features[k] = "None" if v is None else str(v)
            else:
                if v is None or (isinstance(v, float) and np.isnan(v)):
                    numeric_features[k] = np.nan
                else:
                    try:
                        numeric_features[k] = float(v)
                    except (TypeError, ValueError):
                        # fallback: treat uncastable as categorical
                        categorical_features[k] = str(v)

        row = pd.DataFrame({**numeric_features, **categorical_features}, index=[0])

        # ensure all training columns exist and in order
        for col in feature_columns:
            if col not in row.columns:
                row[col] = "None" if col in cat_cols else np.nan
        row = row[feature_columns]

        X = preprocessing_infer(row, params)
        pred = model.predict(X)
        log_price = float(pred[0] if hasattr(pred, "__len__") else pred)
        price = float(np.expm1(log_price))
        return predict_pb2.PredictResponse(price=price)


def serve():
    try:
        port = int(GRPC_PORT)
    except Exception:
        port = 50051
        logger.warning("GRPC_PORT=%r invalid; defaulting to %d", GRPC_PORT, port)

    # Trigger lazy load early so we log the one-time message on startup
    get_artifacts()

    server = grpc.server(futures.ThreadPoolExecutor(max_workers=8))
    predict_pb2_grpc.add_ModelServiceServicer_to_server(ModelService(), server)
    server.add_insecure_port(f"[::]:{port}")
    logger.info("gRPC listening on :%d | artifacts=%s", port, ARTIFACTS_DIR)
    server.start()
    server.wait_for_termination()


if __name__ == "__main__":
    serve()
